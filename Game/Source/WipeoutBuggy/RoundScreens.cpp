#include "RoundScreens.h"
#include "PhonePace.h"
#include "PhoneHeat.h"
#include "Fingers.h"
#include "WorldOff.h"
#include "TowerSquares.h"
#include "FlyerFacts.h"
#include "NameSpelling.h"
#include "PathLines.h"
#include "SeeCar.h"
#include "DrivingEffects.h"
#include "SpeedSwitches.h"
#include "ViewCull.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "Arsenal.h"
#include "Endless.h"
#include "Finds.h"
#include "BuggyPawn.h"
#include "Challenges.h"
#include "Engine/GameViewportClient.h"
#include "Engine/LocalPlayer.h"
#include "FxField.h"
#include "GameSettings.h"
#include "MenuScreens.h"
#include "MergedTowers.h"
#include "Profile.h"
#include "Fingers.h"
#include "Items.h"
#include "LootField.h"
#include "LootScreen.h"
#include "MapActors.h"
#include "MapGate.h"
#include "BuildFraming.h"
#include "TowerSize.h"
#include "MaxAct.h"
#include "Misc/PackageName.h"
#include "Misc/ScopeExit.h"
#include "ShoreKit.h"
#include "SignRoom.h"
#include "ClamAct.h"
#include "FrameCost.h"
#include "MapTrick.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "SceneView.h"
#include "Surprises.h"
#include "TowTower.h"
#include "TowerAct.h"
#include "TowerActor.h"

using namespace Sign;

namespace
{
	FKeyName HintFor(EAct A) { return FGameSettings::Get().Hint(A); }
	/** For everything that pulses or shakes. Stands still when the player wants it calm. */
	float Beat(double T) { return FGameSettings::Live.bCalm ? 0.f : FMath::Sin(T); }

	// The tag takes over from the edge arrow without changing the name or the timer.
	FString ChestTimer(bool bRare, float Seconds)
	{
		const TCHAR* Label = bRare ? TEXT("Rare ") : FNewcomers::NamesChests() ? TEXT("Chest ") : TEXT("");
		return FString::Printf(TEXT("%s%d s"), Label, FMath::CeilToInt(Seconds));
	}

	struct FPathLook { const TCHAR* What; uint32 Color; int32 Tier[6][3]; };
	struct FTowerLook { const TCHAR* Name; const TCHAR* Picture; const TCHAR* Number; const TCHAR* Role; const TCHAR* Meters[3]; int32 Base[3]; FPathLook Path[2]; };
	const FTowerLook Looks[] = {
#include "TowerLooks.inl"
	};
	const FTowerLook* FindLook(FName Type) { for (const FTowerLook& L : Looks) if (Type == L.Name) return &L; return nullptr; }
	const FTowerLook& LookOf(FName Type) { const FTowerLook* Found = FindLook(Type); return Found ? *Found : Looks[0]; }
	// The Storm 2 target rating is for jumps. Overcharge 3 trades them for a single hit.
	int32 TowerMeter(const FTowerLook& Look, const ATowerActor& T, int32 Meter, int32 A, int32 B)
	{
		if (Meter == 2 && A == 2 && B >= 3 && T.Info->Name == "LightningTower") A = 1;
		return FMath::Max(A ? Look.Path[0].Tier[A - 1][Meter] : Look.Base[Meter], B ? Look.Path[1].Tier[B - 1][Meter] : Look.Base[Meter]);
	}
	FString PathName(const FTowerInfo& I, int32 Path) { return FPathLines::DisplayName(I.Paths[Path]); }
	FName SpotId(const TCHAR* Kind, int32 N) { return FName(*FString::Printf(TEXT("%s%d"), Kind, N)); }
	/** Which square of 40 m somebody is in. Both maps count crowds by them. */
	FIntPoint SquareOf(const FSurfer& S) { return FIntPoint(FMath::FloorToInt(S.Pos.X / 4000.), FMath::FloorToInt(S.Pos.Y / 4000.)); }
	/** The small map of a level: its picture, which spot is in its middle in meters, north up, and how many pixels a meter gets. Game/Tools/make_minimaps.py draws the pictures. */
	struct FMiniMap { FString Picture; float X, Y, Scale; bool bPlain = false; };
	/** For every map without numbers of its own: all its roads and places for towers, with 22 m around them. The same sum as in make_minimaps.py, so the picture fits. Without a picture it's plain ground. */
	FMiniMap MeasuredMap(FName Map)
	{
		FBox2f Used(ForceInit);
		for (const FName Table : { FName("map_road_points"), FName("map_sites") }) for (const FDataRow& R : FGameData::Get().Table(Table).Rows) if (R.Name("Map") == Map) Used += FVector2f(R.Num("X"), R.Num("Y"));
		FMiniMap Out{ TEXT("minimap-") + Map.ToString().ToLower(), 0.f, 0.f, .6f };
		if (Used.bIsValid)
		{
			const FVector2f Middle = Used.GetCenter(), Size = Used.GetSize() + FVector2f(44.f, 44.f);
			Out.X = Middle.X; Out.Y = Middle.Y; Out.Scale = FMath::Min(330.f / Size.X, 270.f / Size.Y);
		}
		Out.bPlain = !FPackageName::DoesPackageExist(TEXT("/Game/Art/Screens/") + Out.Picture);
		return Out;
	}
	FMiniMap MiniMapOf(FName Map, bool bLake = false)
	{
		if (Map == "Redwater") return { TEXT("minimap-redwater"), -2.5f, 32.5f, .6011f };
		if (Map == "Dam") return { bLake ? TEXT("minimap-dam-lake") : TEXT("minimap-dam"), -11.3f, 96.5f, .6218f };
		if (Map == "Coast") return { TEXT("minimap-base"), 1.3f, 111.f, .651f };
		static TMap<FName, FMiniMap> Measured;
		if (const FMiniMap* Had = Measured.Find(Map)) return *Had;
		return Measured.Add(Map, MeasuredMap(Map));
	}
	FMiniMap MiniNow = { TEXT("minimap-base"), 1.3f, 111.f, .651f };
	/** Whoever is beyond the edge of the small map stays at its edge. */
	FVector2f MapDot(FVector2f World) { return FVector2f(FMath::Clamp((World.X / 100.f - MiniNow.X) * MiniNow.Scale + 175.f, 14.f, 336.f), FMath::Clamp((World.Y / 100.f + MiniNow.Y) * MiniNow.Scale + 145.5f, 14.f, 277.f)); }
	/** Dustin's mark on the small map. No crowd, chest or tower has this pink. */
	const FLinearColor DustinPink = Hex(0xFF2E7E);
	/** His picture, or a star until it is imported. */
	const TCHAR* DustinIcon() { static const bool bHas = FPackageName::DoesPackageExist(TEXT("/Game/Art/Screens/dustin")); return bHas ? TEXT("dustin") : TEXT("chest"); }
	/** "Kiln Bend road opens", but "King's Road opens". */
	FString RoadOpens(const FString& Name) { return Name + (Name.EndsWith(TEXT("Road")) ? TEXT(" opens") : TEXT(" road opens")); }
	/** What this tier costs, also one further up. Only the next one can have Clamantha's coupon already. */
	int32 TilePrice(const ATowerActor& T, int32 Path, int32 Tier)
	{
		if (Tier == T.Tier[Path] + 1) return T.Price(Path);
		const float Try = ATowerActor::TierPrice[Tier - 1];
		return Try >= 0.f ? FMath::RoundToInt(Try) : T.Info->Upgrades[Path][Tier - 1].XpCost;
	}
	int32 NextTier(const ATowerActor& T, int32 Path) { return T.CanUpgrade(Path) ? T.Tier[Path] + 1 : 0; }
}

void SRoundScreens::Construct(const FArguments&, ARoundController* InOwner)
{
	Owner = InOwner;
	SetCanTick(true);
	SetVisibility(EVisibility::HitTestInvisible);
	if (FCalmScreen::IsOn()) SignSize = 0.f;
}

APlayerController* SRoundScreens::Eyes() const { return Owner.IsValid() ? Owner.Get() : Viewer.Get(); }

bool SRoundScreens::IsModal() const { return Round && (Round->IsBuilding() || Round->IsPaused() || Round->IsPicking() || (!Owner->Menu() && Round->IsOver() && Now - PhaseAt > 1.6)); }

int32 SRoundScreens::CloseToRoad(const FVector& From) const
{
	// Only as far as the view reaches when it opens, and near enough to the road for every kind of tower
	constexpr float View = 12000.f, Beside = 2500.f;
	const FRoadMap& Ground = Round->Map();
	int32 Found = INDEX_NONE;
	float Least = View * View;
	for (int32 i = 0; i < Ground.Sites.Num(); ++i)
	{
		const FVector& Where = Ground.Sites[i].Where;
		const float Away = FVector::DistSquared2D(Where, From);
		if (Away >= Least || Round->TowerAt(i) || Round->IsCrowded(i)) continue;
		bool bRoad = false;
		for (int32 r = 0; r < FMath::Min(Round->RoadsOpen(), Ground.Roads.Num()) && !bRoad; ++r)
			bRoad = Ground.Roads[r].Points.ContainsByPredicate([&](const FVector2f& Point) { return FVector2f::DistSquared(Point, FVector2f(Where.X, Where.Y)) < Beside * Beside; });
		if (bRoad) { Least = Away; Found = i; }
	}
	return Found;
}

void SRoundScreens::Opened()
{
	OpenedAt = Now; Purchases.Clear(); Offer.Reset(); Celebrated.Reset(); Forecast = TowerSigns::FBoard(); Selected.Reset(); bExtendSelection = bViewHeld = false; CompareArea = FBox2f(ForceInit); SaleTarget.Reset(); SoldAt = GoalNoticeAt = -100.;
	bGroup = bAllTiers = bReturnQuick = bPinned = bDraggingCard = bPhoneAll = false;
	RepeatKey = FKey(); bRepeated = false;
	Pick = NAME_None; Pad = INDEX_NONE; Chosen = nullptr; bHeld = bCentre = bMouse = false;
	PanBy = FVector2f::ZeroVector;
	bFollow = false;
	ResetBuildView();
	if (Round && Round->Car())
	{
		const FVector C = Round->Car()->GetActorLocation();
		// Start on the closest square, so the first choice is the one at hand.
		int32 Best = 0;
		for (int32 i = 1; i < Round->Map().Sites.Num(); ++i) if (FVector::DistSquared2D(Round->Map().Sites[i].Where, C) < FVector::DistSquared2D(Round->Map().Sites[Best].Where, C)) Best = i;
		// An empty one should also reach a road that's open, so somebody new doesn't build where nobody walks yet.
		if (!Round->TowerAt(Best)) if (const int32 Useful = CloseToRoad(C); Useful != INDEX_NONE) Best = Useful;
		Spots.Focus(SpotId(Round->TowerAt(Best) ? TEXT("Tower") : TEXT("Pad"), Best));
		if (bOverview) return;
		// Start between the car and the tank, high enough to see where the crowds are.
		LookAt = FMath::Lerp(C, FVector(Round->Map().Tank.X, Round->Map().Tank.Y, C.Z), .45f);
		// The chosen square stays clear of the words and the tower cards below, and of the signs above.
		const FVector& Square = Round->Map().Sites[Best].Where;
		LookAt.X = FMath::Clamp(LookAt.X, Square.X - .36f * Zoom, Square.X + .36f * Zoom);
		LookAt.Y = FMath::Clamp(LookAt.Y, Square.Y - .025f * Zoom, Square.Y + .16f * Zoom);
	}
}

void SRoundScreens::Tick(const FGeometry& Geo, const double Time, const float InDt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_SRoundScreens_Tick);
	const FFrameCost::FScope Cost(FFrameCost::Screens);
	if (FSpeedLab::bNoHud)
	{
		if (!bWasNoHud) { bWasNoHud = true; Invalidate(EInvalidateWidgetReason::Paint); }
		return;
	}
	const bool bHudRestored = bWasNoHud;
	bWasNoHud = false;
	Round = Owner.IsValid() ? Owner->GetRound() : nullptr;
	if (FPhonePace::SkipBetweenWorld() && !bHudRestored && !IsModal() && Round && Round->CountDown() <= 0.f && !(Round->Items() && Round->Items()->IsAiming())) return;
	const float StepInDt = FPhonePace::IsPacing() ? FPhonePace::StepDt() : InDt;
	Now = Sign::Clock(Time); Dt = Sign::FrameStep(StepInDt);
	if (SixTag == TEXT("MERGED!") && Now - SixAt >= 2.5) SixAt = -100.;
	W = Geo.GetLocalSize().X; H = Geo.GetLocalSize().Y; Scale = Geo.Scale;
	HudScale = 1.f; SheetX = 0.f; BuildFraming::Wider = 1.f;
	if (Fingers::Used() && Round && Round->IsBuilding() && !FullBoard())
	{
		const float Wide = W;
		SheetX = Fingers::Safe().Left / FMath::Max(Scale, .01f) * .8f;
		HudScale = FMath::Clamp(FingerSheet, .8f, 1.25f);
		W = (W - 2.f * SheetX) / HudScale; H /= HudScale; Scale *= HudScale;
		BuildFraming::Wider = Wide / HudScale / FMath::Max(W, 1.f);
	}
	if (!Round || !Round->Car()) return;
	if (!Round->IsPicking()) Loot.Reset(); else FWorldOff::Busy(.3); // chest cards stay lively at 60 fps
	const FBuggyState& S = Round->Car()->GetState();
	ShownBoost = FMath::FInterpTo(ShownBoost, S.Boost, Dt, 12.f);
	const float Xp = Round->Xp;
	ShownXp = FMath::Abs(ShownXp - Xp) < 1.f ? Xp : FMath::FInterpTo(ShownXp, Xp, Dt, 9.f);
	ShownTank = FMath::FInterpTo(ShownTank, Round->TankShare(), Dt, 9.f);
	LagTank = LagTank < ShownTank ? ShownTank : FMath::FInterpTo(LagTank, ShownTank, Dt, 2.2f);
	const float Pace = Round->Car()->GetState().Velocity.Size() / 100.f;
	StoodFor = Pace < 2.f ? StoodFor + Dt : 0.f;
	if (Pace > 2.f && Round->Car()->HasDriven() && bHelp && !bHelpAsked) { HelpFade -= Dt / 6.f; if (HelpFade <= 0.f) bHelp = false; }
	// Big while you stand and right after a wave. On the move the road matters more.
	Watch(Pace);
	if (bNextNote) { bNextNote = false; DemoUntil = Now + 5.; FNote Try; for (int32 i = 0; i < int32(ENote::Count); ++i) { Demo = (Demo + 1) % int32(ENote::Count); if (FillNote(ENote(Demo), Try)) break; } }
	const bool bBig = Signs.IsPeeking() || (Round->Wave() == 0 && !Round->Car()->HasDriven());
	SignSize = FMath::FInterpConstantTo(SignSize, bBig ? 1.f : 0.f, Dt, 3.5f);
	if ((int32)Round->GetPhase() != LastPhase) { LastPhase = (int32)Round->GetPhase(); PhaseAt = Now; if (Round->GetPhase() == ERoundPhase::Fighting) bHelp = false; /* the wave sign needs the room, and H brings it back */ if (Round->IsOver()) Spots.Focus("First"); }
	if (!Round->IsPaused()) Asking = 0;

	if (Round->IsBuilding())
	{
		if (const FSpot* F = Spots.Get(); F && !Chosen.IsValid())
		{
			const FString Id = F->Id.ToString();
			const int32 N = Id.StartsWith(TEXT("Pad")) ? FCString::Atoi(*Id.RightChop(3)) : Id.StartsWith(TEXT("Tower")) ? FCString::Atoi(*Id.RightChop(5)) : INDEX_NONE;
			if (Round->Map().Sites.IsValidIndex(N) && !bMouse && bFollow && !bOverview) LookAt = FMath::VInterpTo(LookAt, Round->Map().Sites[N].Where, Dt, 4.f);
			// A see-through tower on the square you are looking at, with its reach.
			const bool bGround = OnGround() || bHeld;
			const FName Type = Id.StartsWith(TEXT("Pad")) && !bGround ? Pick : NAME_None;
			if (!bGround && (bGhostFree || Type != GhostType || (!Type.IsNone() && N != GhostSite)))
			{
				if (Ghost.IsValid()) Ghost->Destroy();
				Ghost = nullptr; GhostType = Type; GhostSite = N; bGhostFree = false;
				if (!Type.IsNone())
				{
					const FTowerSite& Site = Round->Map().Sites[N];
					ATowerActor* G = Round->GetWorld()->SpawnActor<ATowerActor>(ATowerActor::StaticClass(), Round->Stand(N, Type));
					G->Build(Round, Type, &Site, INDEX_NONE);
					if (const int32 Gives = TowerSquares::Of(Site); Gives != TowerSquares::None) { G->Squares = uint8(1 << Gives); G->Reach = TowerSquares::Farther(*G); }
					G->SetGhost(true, Round->CanBuild(N, Type));
					Ghost = G;
				}
			}
		}
		if (OnGround() || bHeld)
		{
			// The same, but on any ground: it follows the pointer, green where it may stand and red where it can't.
			const FString Id = Spots.Current.ToString();
			FVector2f At = HeldAt;
			const bool bSomewhere = bHeld || PointedAt(At);
			const FName Type = !bSomewhere ? NAME_None : !Pick.IsNone() ? Pick : bHeld && Id.StartsWith(TEXT("Card")) ? FName(*Id.Mid(4)) : NAME_None;
			const FName For = !Type.IsNone() ? Type : Round->TowerKinds().Num() ? Round->TowerKinds()[0] : NAME_None;
			Aim = bSomewhere ? FBuildRules::Check(*Round, At, For) : FBuildSpot();
			const FTowerInfo* I = FGameData::Get().Tower(Type);
			const bool bOk = Aim.bOk && I && FClam::Purse(*Round) >= I->BuildXp;
			const bool bMoved = !AimSite.Where.Equals(Aim.Where, 1.) || Type != GhostType || !bGhostFree;
			AimSite.Where = Aim.Where; AimSite.Yaw = Aim.Yaw; AimSite.bAdded = true;
			// With what it will stand on. Beside the map and over cliffs that would only be a very long pole.
			AimSite.Base = Aim.Base < 1500.f ? Aim.Base : 0.f;
			// Some turn on their place, like the ramp.
			if (bSomewhere && bMoved) { Round->Map().Measure(AimSite); AimStand = TowerFit::Stand(*Round, AimSite, Type); }
			if (!bGhostFree || Type != GhostType)
			{
				if (Ghost.IsValid()) Ghost->Destroy();
				Ghost = nullptr; GhostType = Type; GhostSite = INDEX_NONE; bGhostFree = true; bGhostOk = bOk;
				if (I)
				{
					ATowerActor* G = Round->GetWorld()->SpawnActor<ATowerActor>(ATowerActor::StaticClass(), AimStand);
					G->Build(Round, Type, &AimSite, INDEX_NONE);
					G->SetGhost(true, bOk);
					Ghost = G;
				}
			}
			if (Ghost.IsValid())
			{
				if (bOk != bGhostOk) { bGhostOk = bOk; Ghost->SetGhost(true, bOk); }
				if (Ghost->MoveTo(AimStand)) Ghost->SetGhost(true, bOk);
				const int32 Gives = Aim.Square != INDEX_NONE ? TowerSquares::Of(Round->Map().Sites[Aim.Square]) : TowerSquares::None;
				Ghost->Squares = Gives == TowerSquares::None ? 0 : uint8(1 << Gives);
				Ghost->Reach = TowerSquares::Farther(*Ghost);
			}
		}
		else if (bGhostFree && Chosen.IsValid()) { if (Ghost.IsValid()) Ghost->Destroy(); Ghost = nullptr; GhostType = NAME_None; bGhostFree = false; }
		if (Ghost.IsValid()) { Ghost->Animate(Dt, true); Round->Fx()->Disc(Ghost->GetActorLocation(), FMax::Reach(*Ghost), Mustard, .22f); }
		FMax::Preview(*Round, Ghost.Get(), Chosen.Get(), Dt);
		if (MeasuredWidth != W) MeasureMap();
		if (Chosen.IsValid())
		{
			const float Radius = FMax::Reach(*Chosen);
			if (Growing.Get() != Chosen.Get()) { Growing = Chosen; GrowthAt = -100.; }
			else if (Radius > LastRadius + 1.f) { FromRadius = LastRadius; GrowthAt = Now; }
			// The tier-six celebration covers the map. Grow the ring when the map is visible again.
			if (Now - SixAt < 60. && GrowthAt >= SixAt) GrowthAt = Now;
			LastRadius = Radius;
		}
		else
		{
			Growing.Reset();
			if (!PanBy.IsNearlyZero())
			{
				bOverview = bFollow = false;
				const FVector2f Go = PanBy / FMath::Max(1.f, PanBy.Size()) * (Dt * Zoom * PanSpeed * .01f);
				LookAt += FVector(Go.X, Go.Y, 0);
			}
			if (!bOverview)
			{
				LookAt.X = FMath::Clamp(LookAt.X, MapMin.X, MapMax.X);
				LookAt.Y = FMath::Clamp(LookAt.Y, MapMin.Y, MapMax.Y);
				const FVector2f XY(LookAt.X, LookAt.Y);
				LookAt.Z = FMath::FInterpTo(LookAt.Z, double(Round->Crowd()->Grid.HeightAt(XY)), Dt, 6.f);
			}
		}
	}
	else if (Ghost.IsValid()) { Ghost->Destroy(); Ghost = nullptr; GhostType = NAME_None; }
	const bool bFullRate = HudCacheHz <= 0.f || bHudRestored || IsModal() || !Round || Round->CountDown() > 0.f || (Round->Items() && Round->Items()->IsAiming());
	if (bFullRate)
	{
		PaintAccum = 0.f;
		Invalidate(EInvalidateWidgetReason::Paint);
	}
	else
	{
		PaintAccum += StepInDt;
		if (PaintAccum >= 1.f / HudCacheHz)
		{
			PaintAccum = 0.f;
			Invalidate(EInvalidateWidgetReason::Paint);
		}
	}
}

float SRoundScreens::MapBottom() const
{
	// The space above the card rack, including the second row in Endless.
	if (CardAlone()) return H - 20.f;
	if (bCompare) return H - (TwoRows() ? 271.f : 150.f) - (Fingers::Used() ? 22.f : 0.f);
	const bool bTwo = Round->TowerKinds().Num() > 10;
	return H - (bShortCards ? (bTwo ? 340.f : 210.f) : (bTwo ? 524.f : 362.f));
}

void SRoundScreens::MeasureMap()
{
	MeasuredWidth = W;
	BuildFraming::Bounds(Round->Map(), Round->Crowd()->Grid, MapMin, MapMax);
	BuildFraming::Overview(MapMin, MapMax, W, H, MapBottom(), MapFocus, MaxZoom, !bCompare);
	// Panning can still reach valid ground outside the opening frame.
	const FWalkGrid& Grid = Round->Crowd()->Grid;
	if (Grid.IsLoaded())
	{
		MapMin.X = Grid.OriginX(); MapMax.X = MapMin.X + Grid.Width() * Grid.CellSize();
		MapMax.Y = -Grid.OriginY(); MapMin.Y = MapMax.Y - Grid.Height() * Grid.CellSize();
	}
	if (bOverview) { Zoom = MaxZoom; LookAt = MapFocus; }
	else Zoom = FMath::Min(Zoom, MaxZoom);
}

void SRoundScreens::ResetBuildView()
{
	Zoom = StartZoom * 100.f;
	bOverview = bStartWide;
	if (Round && Round->Crowd()) MeasureMap();
}

void SRoundScreens::ZoomBy(float Times)
{
	if (Times > 1.f && Zoom * Times >= MaxZoom)
	{
		bOverview = true;
		Zoom = MaxZoom;
		LookAt = MapFocus;
		return;
	}
	bOverview = false;
	const float Next = FMath::Clamp(Zoom * Times, 7000.f, MaxZoom);
	// A wheel over the card must not zoom into whatever happens to be behind it.
	// Keep the selected foot at the same pixel as the camera pitch changes. That also
	// keeps the card and the range preview beneath a stationary pointer.
	if (bCompare && Chosen.IsValid() && !FullBoard())
	{
		const FVector Anchor = Chosen->GetActorLocation();
		const FVector Delta = Anchor - LookAt;
		const float OldTilt = FMath::DegreesToRadians(MapPitch(Zoom)), Tilt = FMath::DegreesToRadians(MapPitch(Next));
		const float Depth = FMath::Max(1.f, float(Zoom - FMath::Cos(OldTilt) * Delta.Y - FMath::Sin(OldTilt) * Delta.Z));
		const float Row = (FMath::Sin(OldTilt) * Delta.Y - FMath::Cos(OldTilt) * Delta.Z) / Depth;
		const float S = FMath::Sin(Tilt), C = FMath::Cos(Tilt);
		const double Y = (Row * (Next - S * Delta.Z) + C * Delta.Z) / FMath::Max(.1f, S + C * Row);
		LookAt.X = Anchor.X - Delta.X * (Next - C * Y - S * Delta.Z) / Depth;
		LookAt.Y = Anchor.Y - Y;
	}
	// On the open map zoom towards the place under the mouse.
	else if (bMouse && Owner.IsValid() && Round && Times < 1.f && ToSheet(MousePx).Y < MapBottom())
	{
		FVector2f GroundAt;
		if (PointedAt(GroundAt))
		{
			LookAt.X += (GroundAt.X - LookAt.X) * (1.f - Next / Zoom);
			LookAt.Y += (GroundAt.Y - LookAt.Y) * (1.f - Next / Zoom);
		}
	}
	Zoom = Next;
}

float SRoundScreens::MapPitch(float Distance) const
{
	// The shallower angle widens the landscape without discarding any playable cells.
	return BuildFraming::MapPitch(Distance, MaxZoom);
}

float SRoundScreens::TierRadius(const ATowerActor& T, int32 Path, int32 Tier) const
{
	const auto Stats = FGameData::Get().TowerStats(T.Info->Name, Path ? T.Tier[0] : Tier, Path ? Tier : T.Tier[1]);
	const float Pep = Stats.FindRef("PepRadius");
	return Pep > 0.f ? Pep * FMax::Far * TowerSquares::Farther(T) : Stats.FindRef("Range") * 100.f * T.Reach;
}

void SRoundScreens::FrameTower(const ATowerActor& T)
{
	// Measure once per selection. Neither pointing at a tier nor buying one moves the camera.
	FramedModel = FTowerSize::Of(*Round, T);
	FrameRadius = BuildFraming::LocalRadius(FMax::Reach(T));
	if (!FrameRadius) return;
	for (int32 Path : { 0, 1 })
		for (int32 Tier = T.Tier[Path] + 1; Tier <= 6 && T.CanReach(Path, Tier); ++Tier)
			FrameRadius = FMath::Max(FrameRadius, BuildFraming::LocalRadius(TierRadius(T, Path, Tier)));
}

float SRoundScreens::PreviewRadius(const ATowerActor& T) const
{
	const float Current = FMax::Reach(T);
	if (!bGain || T.IsKnockedOut() || !T.CanReach(SubPath, SubTier)) return Current;
	return FMath::Max(Current, TierRadius(T, SubPath, SubTier));
}

FVector2f SRoundScreens::TestTowerBody(FName Id) const
{
	for (const FTowerButton& Button : TowerButtons) if (Button.Id == Id) return Button.Centre;
	return FVector2f(-1, -1);
}

// The game test checks the real projected points, independently of the fit calculation.
bool SRoundScreens::TestFraming(float ExpectedMetres) const
{
	Lens = MakeLens();
	ON_SCOPE_EXIT { Lens.Reset(); };
	const FBox2f Room = FullBoard() ? BuildFraming::PanelSpace(W, H, bLeftSide) : Chosen.IsValid() ? QuickRoom() : BuildFraming::MapSpace(W, MapBottom(), !bCompare);
	const auto Visible = [&](const FVector& Point)
	{
		FVector2f A;
		return Project(Point, A) && A.X >= Room.Min.X - 3 && A.X <= Room.Max.X + 3 && A.Y >= Room.Min.Y - 3 && A.Y <= Room.Max.Y + 3;
	};
	if (Chosen.IsValid())
	{
		const float Radius = PreviewRadius(*Chosen);
		const bool Comparing = bCompare && !FullBoard();
		if (BuildFraming::LocalRadius(Radius) > FrameRadius + 1.f) return false;
		if (Comparing)
		{
			FVector2f At;
			if (!Project(Chosen->GetActorLocation(), At) || !CompareArea.bIsValid) return false;
			if (At.X > CompareArea.Min.X && At.X < CompareArea.Max.X && At.Y > CompareArea.Min.Y && At.Y < CompareArea.Max.Y) return false;
			if (!FrameRadius) return ExpectedMetres <= 0.f;
		}
		FVector2f Lo(W, H), Hi(0, 0);
		const FVector Centre = FShore::Middle(*Chosen);
		for (const float R : { FMax::Reach(*Chosen), Radius, FrameRadius })
		{
			if (!BuildFraming::LocalRadius(R)) continue;
			for (int32 I = 0; I < 120; ++I)
			{
				const float Angle = I * PI / 60.f;
				const FVector Point = Centre + FVector(FMath::Cos(Angle) * R, FMath::Sin(Angle) * R, 0);
				FVector2f XY;
				if (!Visible(Point) || !Project(Point, XY)) return false;
				// Check the painted card and its pointer, independently of the camera's chosen side.
				if (Comparing && (bCardLeft ? XY.X < CompareArea.Max.X + 49.f : XY.X > CompareArea.Min.X - 49.f)) return false;
				Lo = FVector2f::Min(Lo, XY); Hi = FVector2f::Max(Hi, XY);
			}
		}
		if (FullBoard() && (Hi.X - Lo.X) < Room.GetSize().X * .90f && (Hi.Y - Lo.Y) < Room.GetSize().Y * .90f) return false;
		return Radius > 0.f && (ExpectedMetres <= 0.f || FMath::Abs(Radius - ExpectedMetres * 100.f * Chosen->Reach) < 1.f);
	}
	const FName Before = Spots.Current;
	ON_SCOPE_EXIT { Spots.Focus(Before); };
	for (int32 I = 0; I < Round->Map().Sites.Num(); ++I)
	{
		if (!Visible(Round->Map().Sites[I].Where)) return false;
		if (Round->Map().Sites[I].bAdded || Round->TowerAt(I) || Round->IsCrowded(I) || (FBuildRules::bAnywhere && TowerSquares::IsQuiet(Round->Map().Sites[I]))) continue;
		const FName Id = SpotId(TEXT("Pad"), I);
		if (!HoverMap(TestSpot(Id)) || !Spots.Is(Id)) return false;
	}
	for (const FRoad& Road : Round->Map().Roads) for (const FVector2f& A : Road.Points) if (!Visible(FVector(A.X, A.Y, Round->Crowd()->Grid.HeightAt(A)))) return false;
	for (const ATowerActor* T : Round->AllTowers())
	{
		if (MergedTowers::IsMerged(*T) || MergedTowers::Whole(*Round, *T)) continue;
		const int32 Site = T->Site - Round->Map().Sites.GetData();
		const FName Id = SpotId(TEXT("Tower"), Site);
		const FVector2f At = TestSpot(Id);
		if (At.X < 0 || At.X > W || At.Y < 0 || At.Y > MapBottom() || !HoverMap(At) || !Spots.Is(Id)) return false;
	}
	for (const FTowerButton& Button : TowerButtons)
		if (!HoverMap(Button.Centre) || !Spots.Is(Button.Id)) return false;
	return bOverview;
}

FBox2f SRoundScreens::QuickRoom() const
{
	if (bCompare) return FBox2f(FVector2f(18, 145), FVector2f(W - 18, MapBottom() - 12));
	return FBox2f(FVector2f(18, 156), FVector2f(RackWidth() - 16, MapBottom()));
}

void SRoundScreens::BuildView(FVector& Focus, float& Distance) const
{
	Focus = LookAt;
	Distance = Zoom;
	if (!Chosen.IsValid() || (bGroup && !FullBoard())) return;
	if (!FullBoard())
	{
		if (bCompare)
		{
			BuildFraming::CompareView(W, H, MapBottom(), MaxZoom, FShore::Middle(*Chosen), FrameRadius, RangeFill, Focus, Distance);
			return;
		}
		// Keep the island still if the largest reachable ring already fits. Only back up as needed.
		for (int32 I = 0; I < 3; ++I)
		{
			BuildFraming::FFit Room(W, H, QuickRoom(), MapPitch(Distance));
			Room.Include(FShore::Middle(*Chosen) - Focus, FrameRadius * 100.f / RangeFill);
			Room.Apply(Focus, Distance);
		}
		return;
	}
	Focus = FShore::Middle(*Chosen);
	Distance = 7000.f;
	BuildFraming::FFit Fit(W, H, BuildFraming::PanelSpace(W, H, bLeftSide));
	Fit.Include(FVector::ZeroVector, FrameRadius * 100.f / RangeFill);
	if (FTowerSize::bFit)
	{
		const FTowerSize& Model = FramedModel;
		const float PadBy = 100.f / FTowerSize::Fill;
		Fit.Include(Model.Foot - Focus, float(Model.Reach * PadBy));
		Fit.Include(Model.Foot + FVector(0, 0, Model.Height * PadBy) - Focus, float(Model.Reach * PadBy));
	}
	Fit.Apply(Focus, Distance, true);
}

SRoundScreens::FLens SRoundScreens::MakeLens() const
{
	FLens L;
	const APlayerController* Who = Eyes();
	const ULocalPlayer* Me = Who ? Who->GetLocalPlayer() : nullptr;
	FSceneViewProjectionData Data;
	if (!Me || !Me->ViewportClient || !Me->GetProjectionData(Me->ViewportClient->Viewport, Data)) return L;
	L.Matrix = Data.ComputeViewProjectionMatrix();
	L.View = Data.GetConstrainedViewRect();
	L.Scale = Owner.IsValid() ? Owner->ViewScale() : Scale;
	L.bOk = true;
	return L;
}

FVector2f SRoundScreens::ToSheet(FVector2f Pixels) const { return (Pixels / FMath::Max(Owner.IsValid() ? Owner->ViewScale() : 1.f, .01f) - FVector2f(SheetX, 0.f)) / HudScale; }
FVector2f SRoundScreens::PixelsOf(FName Id) const { return (TestSpot(Id) * HudScale + FVector2f(SheetX, 0.f)) * (Owner.IsValid() ? Owner->ViewScale() : 1.f); }
bool SRoundScreens::TwoRows() const { return Round->TowerKinds().Num() > (Fingers::Used() ? 8 : 6); }
bool SRoundScreens::CardAlone() const { return Fingers::Used() && bCompare && Chosen.IsValid() && !bExtendSelection && !FullBoard(); }

bool SRoundScreens::Project(const FVector& World, FVector2f& Out) const
{
	// The same as APlayerController::ProjectWorldLocationToScreen, which works out the whole camera again for every point.
	const FLens Fresh = Lens.IsSet() ? FLens() : MakeLens();
	const FLens& L = Lens.IsSet() ? Lens.GetValue() : Fresh;
	FVector2D P;
	if (!L.bOk || !FSceneView::ProjectWorldToScreen(World, L.View, L.Matrix, P)) return false;
	Out = (FVector2f(P) / FMath::Max(L.Scale, .01f) - FVector2f(SheetX, 0.f)) / HudScale;
	return true;
}

int32 SRoundScreens::OnPaint(const FPaintArgs&, const FGeometry& Geo, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_SRoundScreens_OnPaint);
	const FFrameCost::FScope Cost(FFrameCost::Screens);
	if (FSpeedLab::bNoHud) return Layer;
	SRoundScreens* Me = const_cast<SRoundScreens*>(this);
	if (!Round || !Round->Car() || Round->bQuiet || (Owner->Menu() && Owner->Menu()->IsOpen())) return Layer;
	Lens = MakeLens();
	ON_SCOPE_EXIT { Lens.Reset(); };
	const FPainter Glass(Out, Geo, Layer, Owner->UsingGamepad());
	FPainter P = Glass;
	if (HudScale != 1.f || SheetX != 0.f) P.Geo = Geo.MakeChild(FVector2f(W, H), FSlateLayoutTransform(HudScale, FVector2f(SheetX, 0.f))); // a real scale, so letters stay sharp
	if (Owner->Menu() && !Round->IsBuilding() && !Round->IsPicking())
	{
		// The player's own HUD size, as far as the wave sign stays clear of the tank.
		const float Full = W, FullH = H, K = Fingers::Used() ? 1.f : FMath::Min(FGameSettings::Live.Hud, FMath::Max(1.f, W * .5f / 779.f)); // a phone's signs have fixed places
		Me->W = Full / K; Me->H = FullH / K; Me->HudScale = K;
		FPainter Q = P.Group({ 0, 0 }, { W, H }, K, 0.f, { 0, 0 });
		Me->Drive(Q);
		Me->W = Full; Me->H = FullH; Me->HudScale = 1.f;
		return Q.Layer + 1;
	}
	Spots.Begin();
	if (Round->IsPicking() && Fingers::Used())
	{
		const float K = FMath::Max(Owner->ViewScale(), .01f);
		const FMargin S = Fingers::Safe();
		const FVector2f Room(W - (S.Left + S.Right) / K, H - (S.Top + S.Bottom * .5f) / K);
		Me->PickFit = FMath::Min(Room.Y / Loot.PhoneHigh(), Room.X / Loot.PhoneLeast());
		Me->PickAt = FVector2f(S.Left, S.Top) / K; Me->PickSize = Room / PickFit;
		Sign::SheetSize = PickSize;
		Sign::SheetRim = FMargin(S.Left / K / PickFit, S.Top / K / PickFit, S.Right / K / PickFit, S.Bottom * .5f / K / PickFit);
		FPainter Q = P;
		Q.Geo = Geo.MakeChild(PickSize, FSlateLayoutTransform(PickFit, PickAt));
		Me->Loot.Paint(Q, *Round, Spots, PickSize.X, PickSize.Y, Now, Dt);
		Sign::SheetSize = FVector2f::ZeroVector; Sign::SheetRim = FMargin(0.f);
		Spots.End();
		return Q.Layer + 1;
	}
	Me->PickFit = 1.f; Me->PickAt = FVector2f::ZeroVector;
	if (Round->IsPicking()) Me->Loot.Paint(P, *Round, Spots, W, H, Now, Dt);
	else if (Round->IsPaused()) Me->Pause(P);
	else if (Now - SixAt < 60.0 && Round->IsBuilding()) Me->TierSix(P);
	else if (Round->IsBuilding())
	{
		MapEdge(P);
		if (FullBoard()) { CarrierTags(P); Me->Board(P); } else Me->BuildMap(P);
		if (Selling()) Me->SalePrompt(P);
		else if (FullBoard() && Now - GoalNoticeAt < 3.)
		{
			const FVector2f A(bLeftSide ? W - 650.f : 36.f, 165.f);
			P.Plate(EPlate::Navy, A, { 610, 66 });
			P.Text(GoalNotice, A + FVector2f(305, 14), EFont::ExtraBold, 26, Mustard, EAlign::Center);
		}
	}
	else if (Round->IsOver() && Now - PhaseAt > 1.6) { if (Round->GetPhase() == ERoundPhase::Won) Me->Won(P); else Me->Lost(P); }
	else Me->Drive(P);
	Spots.End();
	if (IsModal() && !(Now - SixAt < 60.0) && !OnGround() && !(IsMapOpen() && bMouse)) Spots.DrawDuck(P, Dt, Now);
	return P.Layer + 1;
}

// ================================================================ driving

void SRoundScreens::Drive(FPainter& P)
{
	if (Round->TankLook() >= 2 && !FSpeedLab::bHideHudTank)
	{
		// Red edge while the tank is leaking badly.
		const float A = (.35f + .3f * Beat(Now * 6.0)) * (FCalmScreen::IsOn() ? .6f : 1.f);
		if (Sign::bBatch) P.EdgeGlow({ W, H }, 90.f, FGameSettings::Live.Danger.CopyWithNewOpacity(A));
		else for (int32 i = 0; i < 7; ++i) { FLinearColor C = FGameSettings::Live.Danger; C.A = A * (1.f - i / 7.f) * .5f; const float T = 12.f + i * 13.f; P.Fill({ 0, 0 }, { W, T }, C); P.Fill({ 0, H - T }, { W, T }, C); P.Fill({ 0, 0 }, { T, H }, C); P.Fill({ W - T, 0 }, { T, H }, C); }
	}
	if (!Round->IsOver() && AItemThrower::bInGame && !FSpeedLab::bHideHudItems) ItemAim(P);
	const bool bFew = FCalmScreen::IsOn();
	SignsWere = SignsNow; SignsNow = FVector2f(0.f, 0.f);
	SignsCovered = MoveTemp(SignsCover); SignsCover.Reset();
	bHelpCovers = bHelp && !Fingers::Used() && HelpFade > .05f && !FSpeedLab::bHideHudChests;
	LearnedWide = TallyWide = 0.f; ChestTagBoxes.Reset(); MarkedBosses.Reset(); NoteLow = 0.f;
	if (Fingers::Used()) DrivePhone(P);
	else if (bFew) DriveCalm(P);
	else
	{
		if (!FSpeedLab::bHideHudWave) WaveSign(P);
		if (!FSpeedLab::bHideHudBoss) BossBar(P);
		const bool bDrops = Round->GetPhase() == ERoundPhase::Fighting; // the wave's sign comes down behind the tank's bar, so that one can always be read
		if (bDrops && !FSpeedLab::bHideHudChests) Banner(P);
		if (!FSpeedLab::bHideHudTank) TankBar(P);
		if (!FSpeedLab::bHideHudMinimap) Minimap(P);
		if (Round->IsEndless() && !FSpeedLab::bHideHudEndless) Record(P);
		if (!FSpeedLab::bHideHudChests) Notes(P, 172.f);
		CarCorner(P);
		if (!FSpeedLab::bHideHudWeapons) { WeaponCorner(P); Covers({ W - 548.f, H - 212.f }, { 548.f, 212.f }); }
		if (!Round->IsOver() && AItemThrower::bInGame && !FSpeedLab::bHideHudItems) { ItemSlots(P); ItemTally(P, ItemsTop); }
		CurseNote(P);
		TutorialTip(P);
	}
	if (!Round->IsOver())
	{
		if (NoteLow > 0.f)
			ChestTagBoxes.Add(FBox2f(FVector2f(0, 0), FVector2f(NoteRight + 8.f, NoteLow + 8.f)));
		ChestTagBoxes.Append(SignsCovered);
		// A boss who stands so close behind the car that he isn't drawn: his face where he is.
		if (FSeeCar::bOn) for (const int32 i : Round->Crowd()->BossIndices())
		{
			const TArray<FSurfer>& All = Round->Crowd()->Surfers;
			FVector2f Spot;
			if (!All.IsValidIndex(i) || All[i].bDead || !All[i].Info->bBoss || All[i].ViewSize > .5f) continue;
			if (!Project(All[i].Pos + FVector(0, 0, 60), Spot)) Spot = FVector2f(W * .5f, H);
			const FVector2f At(FMath::Clamp(Spot.X, W * .5f - 420.f, W * .5f + 420.f), FMath::Clamp(Spot.Y, H * .55f, H - 96.f));
			MarkedBosses.Add(All[i].Id);
			P.Circle(At, 50.f, Red, 5.f, Ink); P.Image(EnemyIcon(All[i].Info->Name), At - FVector2f(42, 42), { 84, 84 });
		}
		if (!FSpeedLab::bHideHudChests) CarrierTags(P);
		if (!FSpeedLab::bHideHudChests && !FSpeedLab::bNoNumbers) ChestTags(P);
		SquareTags(P);
		if (!FSpeedLab::bHideHudEdges)
		{
			Edges(P);
			if (const int32 Group = Round->Nonstop.Warning(Round->Crowd()->Clock()); Group && FNonstop::Num("SurfOn") > 0.f)
			{
				const FString Call = FString::Printf(TEXT("%d %s %s!"), Group, Group == 1 ? TEXT("rider") : TEXT("riders"), Round->Car()->GetState().Velocity.Size2D() >= 100. ? TEXT("ahead") : TEXT("incoming"));
				// Below the car and at the edge, unless a sign is there already.
				const bool bTaken = Round->RepairProgress() > 0.f || RaceSignSeen == Now;
				P.Text(Call, { W * .5f, H - (bTaken ? 236.f : 62.f) }, EFont::Black, 32, Mustard, EAlign::Center, 6);
			}
		}
	}
	if (Round->CountDown() > 0.f && !FSpeedLab::bNoNumbers)
	{
		const float C = Round->CountDown() / .6f, Part = FMath::Frac(C);
		const FPainter G = P.Group({ W * .5f - 200, H * .5f - 170 }, { 400, 260 }, .8f + .5f * Part * Part);
		G.Text(FString::FromInt(FMath::CeilToInt(C)), { 200, 0 }, EFont::Sign, 190, Mustard, EAlign::Center, 14, 8);
		P.Layer = G.Layer;
	}
	if (bFew) return;
	if (!FSpeedLab::bHideHudChests && Round->GetPhase() != ERoundPhase::Fighting) Banner(P);
	if (bHelp && !FSpeedLab::bHideHudChests) Help(P.Faded(FMath::Clamp(HelpFade * 4.f, 0.f, 1.f)));
}

/** In endless mode, under the map: how far you got before, and what this is worth so far. */
void SRoundScreens::Record(const FPainter& P) const
{
	const UProfile* Me = UProfile::Get(Round);
	if (!Me) return;
	const int32 Best = Me->BestExtra(Round->MapName()), Extra = Round->ExtraCleared(), Star = UProfile::EndlessForStar;
	const FVector2f At(W - 30 - 246, 336);
	P.Plate(EPlate::Navy, At, { 246, 212 });
	P.Text(Best >= Star ? TEXT("YOUR RECORD") : Extra >= Star ? TEXT("STAR EARNED") : TEXT("FOR THE STAR"), At + FVector2f(30, 22), EFont::ExtraBold, 25);
	P.Text(FString::Printf(TEXT("Wave %d"), Round->WaveCount() + (Best >= Star ? Best : Star)), At + FVector2f(30, 46), EFont::Black, 42);
	P.Text(TEXT("EARNED SO FAR"), At + FVector2f(30, 112), EFont::ExtraBold, 25);
	P.Piece(TEXT("garage-bolt"), At + FVector2f(30, 142), { 48, 48 });
	P.Text(Number(UProfile::PointsForExtra(Extra, Round->DifficultyName())), At + FVector2f(90, 138), EFont::Black, 46, Mustard);
}

void SRoundScreens::WaveSign(const FPainter& P) const
{
	const FVector2f At(30, 28);
	const bool bReady = Round->GetPhase() == ERoundPhase::Ready;
	// How long until the next one comes by itself. Right after a wave the good news goes first.
	const bool bCounts = bReady && FNonstop::Runs(*Round) && !(Round->Wave() && Now - PhaseAt < 1.4);
	// The wave that is done keeps its number for that moment, then the next one is up.
	const bool bClear = bReady && !bCounts && Round->Wave() && Now - PhaseAt < 3.;
	int32 Possible = 0;
	const int32 Left = bCounts ? FMath::CeilToInt(Round->Nonstop.Left()) : Round->SurfersLeft(&Possible);
	const bool bExtra = Round->IsEndless();
	P.Plate(bExtra ? EPlate::Teal : EPlate::Red, At, { 428, 134 });
	P.Text(bExtra ? TEXT("ENDLESS") : TEXT("WAVE"), At + FVector2f(24, 15), EFont::ExtraBold, 26);
	const FString N = FString::FromInt(FMath::Clamp(bReady && !bClear ? Round->Wave() + 1 : Round->Wave(), 1, bExtra ? 9999 : Round->WaveCount()));
	// "11/30" and endless waves with three digits get smaller together, on the same line, so nothing runs under the dark half.
	const FString Of = bExtra ? FString() : FString::Printf(TEXT("/%d"), Round->WaveCount());
	const float Needs = Measure(N, Font(EFont::Sign, 68)).X + (bExtra ? 0.f : 2.f + Measure(Of, Font(EFont::ExtraBold, 32)).X), Fit = FMath::Min(1.f, 134.f / FMath::Max(Needs, 1.f));
	const float X = P.Text(N, At + FVector2f(24, 38 + 75.f * (1.f - Fit)), EFont::Sign, 68 * Fit);
	if (!bExtra) P.Text(Of, At + FVector2f(24 + X + 2 * Fit, 74 + 32.f * (1.f - Fit)), EFont::ExtraBold, 32 * Fit);
	P.Fill(At + FVector2f(167, 10), { 5, 114 }, Cream);
	P.Fill(At + FVector2f(172, 10), { 246, 114 }, Navy, 9);
	P.Image(TEXT("enemy-surfer"), At + FVector2f(182, 14), { 78, 78 });
	if (bReady && !bCounts) P.Text(bClear ? TEXT("CLEAR!") : TEXT("READY?"), At + FVector2f(264, 34), EFont::Sign, 32);
	else
	{
		const TCHAR* Label = bCounts ? (Left == 1 ? TEXT("SECOND") : TEXT("SECONDS")) : (Possible ? TEXT("MAX LEFT") : TEXT("LEFT"));
		P.Text(Number(Left), At + FVector2f(266, 10), EFont::Black, 58);
		P.Text(Label, At + FVector2f(266, 70), EFont::ExtraBold, 24);
	}
	P.Bar(At + FVector2f(184, 101), { 220, 12 }, bCounts ? Round->Nonstop.Share() : bReady ? 0.f : (float)Left / FMath::Max(Round->SurfersInWave() + Possible, 1), Mustard);
}

void SRoundScreens::TankBar(const FPainter& P0) const
{
	const int32 Mood = Round->TankLook();
	const float Hit = Now - PhaseAt > .2 && Round->Crowd()->Clock() - Round->News.TankHit < .25 ? Beat(Now * 80.0) * 4.f : 0.f;
	const FVector2f At(W * .5f - 305.f + Hit + (Mood == 2 ? Beat(Now * 28.0) * 1.5f : 0.f), 18);
	const FPainter& P = P0;
	const FVector2f B = At + FVector2f(170, 34);
	Covers(At, { 600.f, Mood == 2 ? 206.f : 133.f });
	const FLinearColor Pipe = Mood == 2 && FMath::Frac(Now / .7) > .5 ? Red : Orange;
	P.Fill(B + FVector2f(-14, -8), { 474, 92 }, Hex(0x0E1B28, .5f), 26);
	P.Fill(B - FVector2f(16, 16), { 472, 96 }, Ink, 28); P.Fill(B - FVector2f(12, 12), { 464, 88 }, Pipe, 24); P.Fill(B - FVector2f(5, 5), { 450, 74 }, Ink, 20); P.Fill(B, { 440, 64 }, Empty, 16);
	const float Inner = 414.f;
	P.Fill(B + FVector2f(26, 0), { Inner * LagTank, 64 }, Cream, 14);
	const FLinearColor Body = Mood == 2 ? Red : Water, Crest = Mood == 2 ? Hex(0xFF7B55) : WaterLight;
	const float Wd = Inner * ShownTank;
	P.Fill(B + FVector2f(26, 0), { Wd, 64 }, Body, 14);
	P.Fill(B + FVector2f(28, 2), { FMath::Max(Wd - 4.f, 0.f), 13 }, Crest, 7);
	const float Roll = FMath::Fmod((float)Now * 38.f, 60.f);
	if (Sign::bBatch)
	{
		++P.Layer;
		for (float x = 6.f + Roll; x < Wd - 34.f; x += 60.f) P.LineSame(TArray<FVector2f>{ B + FVector2f(26 + x, 5), B + FVector2f(34 + x, 11), B + FVector2f(44 + x, 13), B + FVector2f(54 + x, 11), B + FVector2f(60 + x, 5) }, Foam, 4.f);
	}
	else for (float x = 6.f + Roll; x < Wd - 34.f; x += 60.f) P.Line(TArray<FVector2f>{ B + FVector2f(26 + x, 5), B + FVector2f(34 + x, 11), B + FVector2f(44 + x, 13), B + FVector2f(54 + x, 11), B + FVector2f(60 + x, 5) }, Foam, 4.f);
	if (!Fingers::Used()) P.Text(TEXT("HIGH TIDE"), B + FVector2f(46, 16), EFont::ExtraBold, 27, Cream, EAlign::Left, 4);
	P.Text(FString::Printf(TEXT("%d%%"), FMath::CeilToInt(ShownTank * 100.f - .01f)), B + FVector2f(424, 4), EFont::Black, 46, Cream, EAlign::Right, 5);
	static const TCHAR* Faces[] = { TEXT("tank-face-calm"), TEXT("tank-face-worried"), TEXT("tank-face-crying") };
	P.Piece(Faces[FMath::Clamp(Mood, 0, 2)], At, { 198, 133 });
	if (Mood == 2)
	{
		P.Plate(EPlate::Red, { W * .5f - 215.f, 170 }, { 430, 52 });
		P.Text(TEXT("TANK IS LEAKING!"), { W * .5f, Fingers::Used() ? 171.f : 179.f }, EFont::Sign, Fingers::Used() ? 40 : 28, Cream, EAlign::Center);
	}
}

void SRoundScreens::BossBar(const FPainter& P)
{
	const FSurfer* B = Round->Crowd()->Boss();
	if (!B) { ShownBoss = 1.f; return; }
	const float Share = FMath::Clamp(B->Health / FMath::Max(B->MaxHealth, 1.f), 0.f, 1.f);
	ShownBoss = Share > ShownBoss ? Share : FMath::FInterpTo(ShownBoss, Share, FMath::Min(float(FApp::GetDeltaTime()), 0.05f), 6.f);
	const FVector2f At(W * .5f - 310.f, Round->TankLook() >= 2 ? 250.f : 178.f);
	Reaches(324.f, At.Y + 100.f); // his picture sticks out
	Covers({ W * .5f - 324.f, At.Y }, { 648.f, 100.f });
	P.Plate(EPlate::Navy, At, { 620, 88 });
	if (Fingers::Used()) P.Text(B->Info->DisplayName, At + FVector2f(108, -6), EFont::Sign, FMath::Min(42.f, 42.f * 480.f / FMath::Max(Measure(B->Info->DisplayName, Font(EFont::Sign, 42)).X, 1.f)), Cream, EAlign::Left, 5);
	else P.Text(B->Info->DisplayName, At + FVector2f(104, 9), EFont::Sign, 30);
	P.Fill(At + FVector2f(100, 46), { 502, 34 }, Ink, 9);
	P.Fill(At + FVector2f(104, 50), { 494.f * ShownBoss, 26 }, Red, 7);
	if (ShownBoss > .02f) P.Fill(At + FVector2f(101 + 494.f * ShownBoss, 50), { 5, 26 }, Cream);
	P.Image(EnemyIcon(B->Info->Name), At + FVector2f(-14, -22), { 122, 122 });
}

void SRoundScreens::Minimap(const FPainter& P) const
{
	const FFrameCost::FScope Cost(FFrameCost::Minimap);
	const FVector2f At(W - 380.f, 28);
	Covers(At, { 380.f, 295.f });
	MiniNow = MiniMapOf(Round->MapName(), Round->MapName() == "Dam" && ADriveMap::WaterAt(Round->GetWorld()) > 300.);
	const FRoadMap& M = Round->Map();
	const int32 Open = Round->RoadsOpen();
	const bool bUseMiniCache = FViewCull::bMinimapCache;
	const bool bMiniRoadsDirty = !bUseMiniCache || MiniCacheMap != Round->MapName() || MiniCacheOpen != Open
		|| MiniCachePlain != MiniNow.bPlain || MiniCacheAt != At
		|| MiniCacheScale != MiniNow.Scale || MiniCacheX != MiniNow.X || MiniCacheY != MiniNow.Y;
	if (bMiniRoadsDirty)
	{
		MiniCacheMap = Round->MapName();
		MiniCacheOpen = Open;
		MiniCachePlain = MiniNow.bPlain;
		MiniCacheAt = At;
		MiniCacheScale = MiniNow.Scale;
		MiniCacheX = MiniNow.X;
		MiniCacheY = MiniNow.Y;
		MiniCacheAllRoads.Reset();
		if (MiniNow.bPlain)
		{
			MiniCacheAllRoads.Reserve(M.Roads.Num());
			for (const FRoad& Road : M.Roads)
			{
				TArray<FVector2f>& LinePts = MiniCacheAllRoads.AddDefaulted_GetRef();
				for (int32 k = 0; k < Road.Points.Num(); k += 6) LinePts.Add(At + MapDot(Road.Points[k]));
			}
		}
		MiniCacheOpenRoads.Reset();
		const int32 OpenCount = FMath::Min(Open, M.Roads.Num());
		MiniCacheOpenRoads.Reserve(OpenCount);
		for (int32 i = 0; i < OpenCount; ++i)
		{
			TArray<FVector2f>& LinePts = MiniCacheOpenRoads.AddDefaulted_GetRef();
			for (int32 k = 0; k < M.Roads[i].Points.Num(); k += 6) LinePts.Add(At + MapDot(M.Roads[i].Points[k]));
		}
		MiniCacheDotsTime = -100.0; // refresh dots whenever map layout/bounds change
	}
	if (MiniNow.bPlain)
	{
		P.Outlined(At, { 350, 291 }, Cream, 22.f); P.Fill(At + FVector2f(10, 10), { 330, 271 }, Hex(0xA9B09A), 12.f);
		for (const TArray<FVector2f>& LinePts : MiniCacheAllRoads) P.Line(LinePts, Hex(0x7E7A66), 6.5f);
	}
	else P.Piece(MiniNow.Picture, At, { 350, 291 });
	if (Sign::bBatch && MiniCacheOpenRoads.Num() > 0)
	{
		++P.Layer;
		for (int32 i = 0; i < MiniCacheOpenRoads.Num(); ++i) P.LineSame(MiniCacheOpenRoads[i], Ink, 12.f);
		++P.Layer;
		for (int32 i = 0; i < MiniCacheOpenRoads.Num(); ++i) P.LineSame(MiniCacheOpenRoads[i], RoadTints[i % 4], 6.5f);
	}
	else for (int32 i = 0; i < MiniCacheOpenRoads.Num(); ++i)
	{
		P.Line(MiniCacheOpenRoads[i], Ink, 12.f); P.Line(MiniCacheOpenRoads[i], RoadTints[i % 4], 6.5f);
	}
	if (FMapTrick* Trick = FMapTrick::Get())
	{
		TArray<FMapLine> Own;
		Trick->Lines(Own);
		for (const FMapLine& Is : Own)
		{
			TArray<FVector2f> L;
			for (const FVector2f& Dot : Is.Points) L.Add(At + MapDot(Dot));
			if (L.Num() > 1) P.Line(L, Is.Color, Is.Width);
		}
	}
	// Crowds: everyone within the same square of the map (cached at 20 Hz when enabled)
	const float Pulse = 1.f + .08f * Beat(Now * 6.0);
	if (!bUseMiniCache || Now < MiniCacheDotsTime || Now - MiniCacheDotsTime >= 0.05)
	{
		MiniCacheDotsTime = Now;
		MiniScratchGroups.Reset();
		for (const FSurfer& S : Round->Crowd()->Surfers) if (!S.bDead) { auto& G = MiniScratchGroups.FindOrAdd(SquareOf(S)); G.Key += S.Flat(); ++G.Value; }
		MiniCacheDots.Reset();
		MiniCacheDots.Reserve(MiniScratchGroups.Num());
		for (const auto& G : MiniScratchGroups)
		{
			const FVector2f DotPos = At + MapDot(G.Value.Key / G.Value.Value);
			MiniCacheDots.Emplace(DotPos.X, DotPos.Y, 4.f + FMath::Sqrt((float)G.Value.Value) * 1.5f);
		}
	}
	if (Sign::bBatch)
	{
		TArray<FVector3f> PulsedDots;
		PulsedDots.Reserve(MiniCacheDots.Num());
		for (const FVector3f& Dot : MiniCacheDots) PulsedDots.Emplace(Dot.X, Dot.Y, Dot.Z * Pulse);
		P.Discs(PulsedDots, FGameSettings::Live.Danger, 3.f, Cream);
	}
	else for (const FVector3f& Dot : MiniCacheDots) P.Circle(FVector2f(Dot.X, Dot.Y), Dot.Z * Pulse, FGameSettings::Live.Danger, 3.f);
	if (Sign::bBatch)
	{
		struct FPin { FVector2f At; bool bOut, bFree; };
		TArray<FPin> Pins; Pins.Reserve(Round->AllTowers().Num());
		bool bAnyOut = false;
		for (const ATowerActor* T : Round->AllTowers())
		{
			if (MergedTowers::IsMerged(*T)) continue;
			if (T->bTowed) continue; // it's where the truck is
			const bool bOut = T->IsKnockedOut();
			bAnyOut |= bOut;
			Pins.Add({ At + MapDot(FVector2f(T->GetActorLocation().X, T->GetActorLocation().Y)), bOut, T->IsReady() });
		}
		if (Pins.Num())
		{
			++P.Layer;
			for (const FPin& Pin : Pins)
				if (Pin.bOut) P.FillSame(Pin.At - FVector2f(8, 8), { 16, 16 }, Ink, 3);
				else P.FillSame(Pin.At - FVector2f(9.5f, 9.5f), { 19, 19 }, Cream, 6);
			++P.Layer;
			for (const FPin& Pin : Pins) if (!Pin.bOut) P.FillSame(Pin.At - FVector2f(6.5f, 6.5f), { 13, 13 }, Pin.bFree ? Purple : Teal, 3);
			if (bAnyOut)
			{
				++P.Layer;
				for (const FPin& Pin : Pins) if (Pin.bOut) { P.LineSame(TArray<FVector2f>{ Pin.At - FVector2f(6, 6), Pin.At + FVector2f(6, 6) }, Red, 5); P.LineSame(TArray<FVector2f>{ Pin.At + FVector2f(-6, 6), Pin.At + FVector2f(6, -6) }, Red, 5); }
			}
		}
	}
	else for (const ATowerActor* T : Round->AllTowers())
	{
		if (MergedTowers::IsMerged(*T) || T->bTowed) continue; // its two halves have their pins, and one on the hook is where the truck is
		const FVector2f C = At + MapDot(FVector2f(T->GetActorLocation().X, T->GetActorLocation().Y));
		if (T->IsKnockedOut()) { P.Fill(C - FVector2f(8, 8), { 16, 16 }, Ink, 3); P.Line(TArray<FVector2f>{ C - FVector2f(6, 6), C + FVector2f(6, 6) }, Red, 5); P.Line(TArray<FVector2f>{ C + FVector2f(-6, 6), C + FVector2f(6, -6) }, Red, 5); }
		else P.Outlined(C - FVector2f(6.5f, 6.5f), { 13, 13 }, T->IsReady() ? Purple : Teal, 3, 3, Cream);
	}
	for (const FChest& C : Round->Loot()->Chests())
	{
		if (C.bLeaving) continue;
		const FVector2f D = At + MapDot(FVector2f(C.At.X, C.At.Y));
		const float R = (C.bGold ? 13.f : 9.f) * Pulse;
		P.Line(TArray<FVector2f>{ D + FVector2f(0, -R), D + FVector2f(R, 0), D + FVector2f(0, R), D + FVector2f(-R, 0), D + FVector2f(0, -R) }, Cream, 9.f);
		P.Line(TArray<FVector2f>{ D + FVector2f(0, -R), D + FVector2f(R, 0), D + FVector2f(0, R), D + FVector2f(-R, 0), D + FVector2f(0, -R) }, (FCalmScreen::bGoldChests || C.bGold) ? Mustard : Purple, 5.f);
		P.Fill(D - FVector2f(5, 5), { 10, 10 }, (FCalmScreen::bGoldChests || C.bGold) ? Mustard : Purple, 2);
	}
	// Dustin, the one who sucks in all XP: hot pink with a star. While he does, every star on its way to him is a dot.
	if (const ASurprises* S = ASurprises::Of(Round))
	{
		if (Sign::bBatch)
		{
			TArray<FVector3f> Stars;
			S->Dustin.EachStar([&](const FVector& Star) { const FVector2f D = At + MapDot(FVector2f(Star.X, Star.Y)); Stars.Emplace(D.X, D.Y, 3.f); });
			P.Discs(Stars, Mustard, 0.f, Cream, 10);
		}
		else S->Dustin.EachStar([&](const FVector& Star) { P.Circle(At + MapDot(FVector2f(Star.X, Star.Y)), 3.f, Mustard, 0); });
		// His little ones: the same pink, smaller and without the star.
		S->Little.Each([&](const FLittleDustins::FOne& O) { const FVector2f D = At + MapDot(FVector2f(O.At.X, O.At.Y)); P.Circle(D, 14.f, Ink, 0); P.Circle(D, 11.5f, DustinPink, 0); P.Star(D, 10.f, Cream); }); // the dark ring and the star keep it apart from the red crowds
		if (S->Dustin.IsWaiting())
		{
			const FVector2f D = At + MapDot(FVector2f(S->Dustin.Where().X, S->Dustin.Where().Y));
			P.Circle(D, 14.f * Pulse, Cream, 0); P.Circle(D, 11.5f * Pulse, DustinPink, 0); P.Star(D, 9.f * Pulse, Mustard);
		}
	}
	// A live carrier has the same chest picture as its badge. Hold the map open to find one behind the car.
	if (ALootField::bShowCarriers) for (const FSurfer& S : Round->Crowd()->Surfers)
	{
		if (!S.bChestCarrier || S.bDead || S.bOurs) continue;
		const FVector2f Dot = At + MapDot(S.Flat());
		P.Circle(Dot, 16.f, Ink);
		P.Circle(Dot, 13.f, Mustard);
		P.Image(TEXT("chest"), Dot - FVector2f(13, 13), { 26, 26 });
	}
	const FVector2f Tk = At + MapDot(M.Tank);
	P.Circle(Tk, 16, Ink); P.Circle(Tk, 12.5f, Water, 0); P.Line(TArray<FVector2f>{ Tk + FVector2f(0, -8), Tk + FVector2f(4.5f, 0), Tk + FVector2f(0, 4), Tk + FVector2f(-4.5f, 0), Tk + FVector2f(0, -8) }, Cream, 3);
	const FVector C = Round->Car()->GetActorLocation();
	const float Yaw = FMath::DegreesToRadians(Round->Car()->GetActorRotation().Yaw);
	const FVector2f F(FMath::Cos(Yaw), FMath::Sin(Yaw)), R(-F.Y, F.X), O = At + MapDot(FVector2f(C.X, C.Y));
	const TArray<FVector2f> Arrow = { O + F * 17.f, O - F * 12.f + R * 13.f, O - F * 5.f, O - F * 12.f - R * 13.f, O + F * 17.f };
	P.Line(Arrow, Ink, 9.f); P.Line(Arrow, Mustard, 5.f); P.Line(TArray<FVector2f>{ O + F * 10.f, O - F * 5.f }, Mustard, 9.f);
}

void SRoundScreens::CarCorner(const FPainter& P) const
{
	Covers({ 0.f, H - 234.f }, { 540.f, 234.f });
	if (!FSpeedLab::bHideHudCar) LifeRing(P);
	if (!FSpeedLab::bHideHudBoost) { XpCount(P); BoostBoard(P); }
	if (!FSpeedLab::bHideHudBuild) { BuildHint(P); TrickButton(P); }
	if (!FSpeedLab::bHideHudBuild && !FSpeedLab::bNoNumbers) TrickCall(P);
}

void SRoundScreens::LifeRing(const FPainter& P) const
{
	const float Hp = Round->CarHealth() / FMath::Max(Round->CarMax(), 1.f) * 100.f;
	const bool bLow = Hp <= 30.f;
	const double SinceHit = Round->Crowd()->Clock() - Round->News.CarHit;
	const float Jolt = SinceHit < .3 ? Beat(Now * 90.0) * 6.f : bLow ? Beat(Now * 24.0) * 2.f : 0.f;
	const FVector2f Ring(26 + Jolt, H - 26 - 208);
	P.Piece(FString::Printf(TEXT("life-ring-%d"), FMath::Clamp(FMath::CeilToInt(Hp / 12.5f), 0, 8)), Ring, { 208, 208 });
	if (bLow) P.Circle(Ring + FVector2f(104, 104), 58, DarkRed);
	P.Image(FChallenges::Icon(Round->DriverName(), true, bLow), Ring + FVector2f(44, 40), { 121, 121 });
	P.Text(FString::FromInt(FMath::CeilToInt(Hp - .01f)), Ring + FVector2f(104, 156), EFont::Black, 58, Cream, EAlign::Center, 5);
	// One face on the rim, never a second sign across the road. Map hazards have no enemy portrait.
	if (FDrivingEffects::bOn && FDrivingEffects::bHitSource && SinceHit >= 0. && SinceHit < 1.25
		&& FGameData::Get().Enemies.Contains(Round->News.CarHitBy))
	{
		const FVector2f Spot = Ring + FVector2f(175, 36);
		const FPainter Badge = P.Faded(float(FMath::Min(1., (1.25 - SinceHit) * 5.)));
		Badge.Circle(Spot, 42.f, Red, 5.f, Ink);
		Badge.Image(EnemyIcon(Round->News.CarHitBy), Spot - FVector2f(36, 36), { 72, 72 });
		P.Layer = Badge.Layer;
	}
}

void SRoundScreens::XpCount(const FPainter& P, float Down) const
{
	const FVector2f Stack(248, H - 36 - 74 + Down);
	const float Bump = Round->Crowd()->Clock() - Round->News.XpGained < .16 ? 1.2f : 1.f;
	P.Piece(TEXT("xp-star"), Stack + FVector2f(40 - 40 * Bump, -92 + 40 - 40 * Bump), FVector2f(80, 80) * Bump);
	P.Text(Number(FMath::RoundToInt(ShownXp)), Stack + FVector2f(90, -92), EFont::Black, 66, Cream, EAlign::Left, 5);
}

void SRoundScreens::BoostBoard(const FPainter& P) const
{
	const FVector2f Stack(248, H - 36 - 74);
	const bool bFull = ShownBoost > .99f;
	const float Grow = bFull ? 1.f + .03f * Beat(Now * 9.0) : 1.f;
	const FPainter B = P.Group(Stack, { 356, 74 }, Grow);
	B.Piece(TEXT("boost-empty"), { 0, 0 }, { 356, 75 });
	if (ShownBoost > .01f)
	{
		// The full board, cut off where the boost ends.
		const FVector2f Whole = PictureSize(TEXT("boost-full"));
		const float K = 356.f / (Whole.X - 104.f), Cut = FMath::Clamp((52.f + (Whole.X - 104.f) * ShownBoost) / Whole.X, 0.f, 1.f);
		static TSharedPtr<FSlateBrush> Part;
		if (!Part) Part = MakeShared<FSlateBrush>(PictureToKeep(TEXT("boost-full")));
		static const FVector2f StartUV = PictureStart(TEXT("boost-full"));
		Part->SetUVRegion(FBox2f(StartUV, FVector2f(FMath::Lerp(StartUV.X, 1.f, Cut), 1.f)));
		FSlateDrawElement::MakeBox(B.Out, ++B.Layer, B.Geo.ToPaintGeometry(FVector2f(Whole.X * K * Cut, Whole.Y * K), FSlateLayoutTransform(FVector2f(-52 * K, -52 * K))), Part.Get(), ESlateDrawEffect::None, FLinearColor(1.f, 1.f, 1.f, B.Fade));
		P.Layer = B.Layer;
	}
	B.Text(TEXT("BOOST"), { 50, 19 }, EFont::Black, 30, Cream, EAlign::Left, 4);
	P.Layer = B.Layer;
}

void SRoundScreens::BuildHint(const FPainter& P) const
{
	if (Round->HasAffordable() && Round->GetPhase() != ERoundPhase::Won)
	{
		int32 Free = 0, Broken = 0, Ready = 0;
		for (const ATowerActor* T : Round->AllTowers()) if (!MergedTowers::IsMerged(*T)) { Free += T->bFree; Broken += T->IsBroken(); Ready += T->IsReady() && !T->IsKnockedOut(); }
		const FString S = Broken ? TEXT("Fix a tower") : Free ? FString::Printf(TEXT("Build: %d free upgrade%s"), Free, Free > 1 ? TEXT("s") : TEXT("")) : Ready ? FString::Printf(TEXT("%d tower%s saved enough"), Ready, Ready > 1 ? TEXT("s have") : TEXT(" has")) : Round->AllTowers().Num() ? TEXT("Build or upgrade") : TEXT("Build a tower (pauses)");
		const float KW = FPainter::KeyWidth(HintFor(EAct::Build), P.bPad), TW = Measure(S, Font(EFont::ExtraBold, 28)).X;
		const FVector2f A(26, H - 26 - 208 - 22 - 78);
		P.Plate(Ready || Broken ? EPlate::Mustard : EPlate::Teal, A, { KW + TW + 58, 74 });
		Covers(A, { KW + TW + 58, 74 });
		P.Key(HintFor(EAct::Build), A + FVector2f(20, 14));
		P.Text(S, A + FVector2f(34 + KW, 19), EFont::ExtraBold, 28, Ready || Broken ? Ink : Cream);
	}
}

void SRoundScreens::TrickButton(const FPainter& P) const
{
	// The trick button: full when it's ready, and it empties while the car surfs.
	const FCarTrick& Trick = Round->Trick;
	if (Trick.Exists() && !Round->IsOver())
	{
		if (SeenRefused != Trick.Refused) { SeenRefused = Trick.Refused; const_cast<SRoundScreens*>(this)->Shake("Trick"); }
		// Next to a tower, and with one on the hook, the tow truck's button is for that.
		bool bTowNow = true;
		const FString Tow = FTow::Sign(*Round, bTowNow);
		const float Full = !Tow.IsEmpty() ? float(bTowNow) : Trick.Charge(); const bool bReady = Full >= 1.f && !Trick.IsOn();
		const FString S = !Tow.IsEmpty() ? Tow : FString(Trick.Title());
		const float KW = FPainter::KeyWidth(HintFor(EAct::Trick), P.bPad), TW = Measure(S, Font(EFont::ExtraBold, 28)).X, Wide = KW + TW + 58;
		const FVector2f A(26 + ShakeOf("Trick"), H - 26 - 208 - 22 - 78 - 86);
		P.Plate(bReady ? EPlate::Teal : EPlate::Navy, A, { Wide, 74 });
		Covers(A, { Wide, 74 });
		if (!bReady) P.Fill(A + FVector2f(8, 8), { FMath::Max((Wide - 16) * Full, 4.f), 58 }, Trick.IsOn() ? Mustard : NavyLight, 9);
		P.Key(HintFor(EAct::Trick), A + FVector2f(20, 14));
		// While it runs, the name lies half on the yellow bar and half on the dark sign. Dark letters vanished on the dark half, so it gets an outline instead.
		const float Rim = Trick.IsOn() ? FCalmScreen::TrickOutline : 0.f;
		P.Text(S, A + FVector2f(34 + KW, 19), EFont::ExtraBold, 28, Rim > 0.f || !Trick.IsOn() || Full <= .5f ? Cream : Ink, EAlign::Left, Rim);
	}
}

void SRoundScreens::TrickCall(const FPainter& P) const
{
	// Trick call, by the boost bar it fills
	const float T = Round->Crowd()->Clock() - Round->News.Trick, Stay = Round->News.TrickText == AFinds::CartWords ? 6.f : CallStay();
	if (T < Stay && !IsArrival())
	{
		float Angle; const float Sc = Slam(T / .32f, Angle) * CallSize;
		// Above the signs for building and the trick, so nothing covers anything
		const FPainter C = P.Group({ 34, H - 446 - 110 }, { 900, 110 }, Sc, Angle - 4.f, { 0, 1 }).Faded(FMath::Clamp((Stay - T) * 5.f, 0.f, 1.f));
		C.Text(CallText(), { 0, -6 }, EFont::Sign, 68, Mustard, EAlign::Left, 7, 6);
		if (T > .18f) C.Text(Round->News.TrickWorth, { 8, 76 }, EFont::Black, 40, Cream, EAlign::Left, 5);
		P.Layer = C.Layer;
	}
}

namespace
{
	/** Every item has its own color: the drawn ring and the picture. */
	FLinearColor ItemColor(int32 Slot) { return Slot ? Hex(0x2BC4BC) : Mustard; }
}

void SRoundScreens::ItemSlots(const FPainter& P) const
{
	const AItemThrower* T = Round->Items();
	if (!T) return;
	if (SeenNoItem != T->Refused) { SeenNoItem = T->Refused; const_cast<SRoundScreens*>(this)->Shake(T->RefusedSlot ? FName("Item1") : FName("Item0")); }
	for (int32 i = 0; i < AItemThrower::Slots; ++i)
	{
		const bool bReady = T->Left(i) > 0, bInHand = T->HeldSlot() == i;
		// More of them than before: it hops a second time and swells for a moment.
		const float Grew = T->SinceGrown(i), Since = Grew < .9f ? FMath::Fmod(Grew, .45f) : T->SinceFilled(i);
		const bool bMoves = !FGameSettings::Live.bCalm;
		const float Hop = Since < .45f && bMoves ? FMath::Sin(Since / .45f * PI) * 22.f : 0.f, R = (bInHand ? 53.f : 47.f) + (Grew < .9f && bMoves ? 7.f * FMath::Sin(Grew / .9f * PI) : 0.f);
		// Above the weapons, side by side
		const FVector2f C(W - 28 - 186 - 60 + i * 138 + ShakeOf(i ? FName("Item1") : FName("Item0")), H - 28 - 178 - 74 - Hop);
		// Ready is a bright disc that breathes, waiting is a dark one with a clock around it. That's enough for the corner of an eye.
		if (bReady && !bInHand) P.Circle(C, R + 9.f + (bMoves ? 5.f * FMath::Sin(float(Now) * 4.f) : 0.f), ItemColor(i).CopyWithNewOpacity(.4f));
		P.Circle(C, R + 5.f, Ink);
		P.Circle(C, R, bInHand ? Cream : bReady ? ItemColor(i) : NavyLight, bInHand ? 7.f : 4.f, bInHand ? ItemColor(i) : bReady ? Cream : Hex(0x6C7E8E));
		if (!bReady && AItemThrower::AgainOf(i) > 0.f)
		{
			const auto Around = [&](float Share)
			{
				TArray<FVector2f, TInlineAllocator<48>> Rim;
				const int32 Dots = FMath::Max(FMath::CeilToInt(40.f * Share), 1);
				for (int32 k = 0; k <= Dots; ++k) { const float A = -PI * .5f + 2.f * PI * Share * k / Dots; Rim.Add(C + FVector2f(FMath::Cos(A), FMath::Sin(A)) * (R + 5.f)); }
				return Rim;
			};
			P.Line(Around(1.f), Ink, 19.f);
			if (T->Charge(i) > .01f) P.Line(Around(T->Charge(i)), ItemColor(i), 12.f);
		}
		const FLinearColor Tint = bReady ? FLinearColor::White : FLinearColor(.35f, .38f, .42f, .8f);
		const TCHAR* Face = i ? TEXT("item-goat") : TEXT("item-grandpa");
		// One, or a group with its number, because five small pictures are only a heap. The one in front is drawn last.
		static const FVector3f One[] = { { 0, -8, 96 } }, Three[] = { { -23, -20, 62 }, { 23, -20, 62 }, { 0, -4, 82 } };
		const int32 Grows = AItemThrower::StepOf(i);
		for (const FVector3f& F : Grows == 0 ? TConstArrayView<FVector3f>(One) : TConstArrayView<FVector3f>(Three)) P.Image(Face, C + FVector2f(F.X - F.Z * .5f, F.Y - F.Z * .5f), { F.Z, F.Z }, Tint);
		// What it does, without a word: his shout runs out to both sides, and the goat goes for somebody and hits.
		const FLinearColor Mark = bReady ? ItemColor(i) : Hex(0x6C7E8E);
		if (!i && bReady)
		{
			const float Beat = bReady && bMoves ? FMath::Fmod(float(Now) * 1.2f, 1.f) : 1.f;
			for (int32 k = 0; k < 2; ++k) for (const float Way : { -1.f, 1.f })
			{
				TArray<FVector2f, TInlineAllocator<8>> Arc;
				for (int32 a = -3; a <= 3; ++a) { const float A = a * .13f; Arc.Add(C + FVector2f(FMath::Cos(A) * Way, FMath::Sin(A)) * (R + 11.f + 8.f * k)); }
				const float Full = FMath::Clamp(Beat * 3.f - k, .35f, 1.f);
				P.Line(Arc, Ink.CopyWithNewOpacity(Full), 9.f); P.Line(Arc, Mark.CopyWithNewOpacity(Full), 5.f);
			}
		}
		else if (i && bReady)
		{
			const FVector2f Hit = C + FVector2f(R - 4.f, -R + 10.f);
			P.Star(Hit, 22.f, bReady ? Mustard : Mark, bReady && bMoves ? 14.f * FMath::Sin(float(Now) * 5.f) : 0.f);
		}
		if (Grows > 0)
		{
			const FVector2f B = C + FVector2f(-R + 8.f, -R + 10.f);
			P.Circle(B, 24.f, bReady ? Red : Hex(0x6C7E8E), 4.f, Cream);
			P.Text(FString::FromInt(AItemThrower::CrewOf(i)), B - FVector2f(0, 23), EFont::Black, 38, Cream, EAlign::Center);
		}
		if (T->Left(i) > 1) P.Text(FString::Printf(TEXT("%d"), T->Left(i)), C + FVector2f(34, -52), EFont::Black, 34, Cream, EAlign::Center, 5);
		const EAct Item = i ? EAct::Item2 : EAct::Item1;
		const FKey MouseKey = FGameSettings::Get().KeyOf(Item, FGameSettings::Mouse);
		if (P.bPad || (MouseKey != EKeys::LeftMouseButton && MouseKey != EKeys::RightMouseButton))
		{
			const FKeyName K = HintFor(Item);
			const float CapScale = FMath::Min(1.f, 100.f / FPainter::KeyWidth(K, P.bPad));
			P.Key(K, C + FVector2f(-FPainter::KeyWidth(K, P.bPad, CapScale)*.5f, R - 24), CapScale);
		}
		else
		{
			// A little mouse, with the button to press filled in
			const FVector2f M = C + FVector2f(-17, R - 26);
			P.Outlined(M, { 34, 46 }, Cream, 15, 4, Ink);
			P.Fill(M + FVector2f(MouseKey == EKeys::RightMouseButton ? 18 : 5, 5), { 11, 16 }, Red, 4);
			P.Fill(M + FVector2f(5, 22), { 24, 3 }, Ink);
			P.Fill(M + FVector2f(15.5f, 4), { 3, 19 }, Ink);
		}
	}
}

float SRoundScreens::TallyHigh() const
{
	const AItemThrower* T = Round->Items();
	return !T || FSpeedLab::bNoNumbers || !AItemThrower::bInGame ? 0.f : 94.f * (T->IsTelling(0) + T->IsTelling(1));
}

void SRoundScreens::ItemTally(const FPainter& P, float Above) const
{
	const AItemThrower* T = Round->Items();
	if (!T || FSpeedLab::bNoNumbers) return;
	// It counts up while they're still at it, and goes soon after.
	float Y = H - Above - 94.f;
	for (int32 i = AItemThrower::Slots - 1; i >= 0; --i)
	{
		if (!T->IsTelling(i)) continue;
		const bool bMore = AItemThrower::CrewOf(i) > 1;
		const FString Who = i ? (bMore ? TEXT("Goats: ") : TEXT("Goat: ")) : (bMore ? TEXT("Grandpas: ") : TEXT("Grandpa: ")), Many = Number(T->Told(i)), Does = i ? TEXT(" butted away") : TEXT(" sent flying");
		const float A = Measure(Who, Font(EFont::Black, 40)).X, B = Measure(Many, Font(EFont::Sign, 56)).X, C = Measure(Does, Font(EFont::Black, 40)).X, Wide = A + B + C + 56.f;
		const FPainter Q = P.Faded(FMath::Clamp((AItemThrower::TellsFor - T->SinceTold(i)) * 3.f, 0.f, 1.f));
		const FVector2f At(W - 28.f - Wide, Y);
		Q.Plate(EPlate::Navy, At, { Wide, 84 });
		TallyWide = FMath::Max(TallyWide, Wide);
		Q.Text(Who, At + FVector2f(28, 17), EFont::Black, 40);
		Q.Text(Many, At + FVector2f(28 + A, 6), EFont::Sign, 56, ItemColor(i));
		Q.Text(Does, At + FVector2f(28 + A + B, 17), EFont::Black, 40);
		P.Layer = Q.Layer;
		Y -= 94.f;
	}
}

void SRoundScreens::ItemAim(const FPainter& P) const
{
	const AItemThrower* T = Round->Items();
	if (!T) return;
	if (!FSpeedLab::bNoNumbers) for (const AItemThrower::FHit& Hit : T->Hits)
	{
		FVector2f O;
		if (!AItemThrower::bShowHits || !Project(Hit.At + FVector(0, 0, 260), O)) continue;
		const FPainter Q = P.Faded(FMath::Clamp((1.6f - Hit.Age) * 3.f, 0.f, 1.f));
		Q.Text(Hit.People ? FString::Printf(TEXT("%d hit"), Hit.People) : FString(TEXT("Nobody")), O - FVector2f(0, 40 + 50 * EaseOut(FMath::Min(Hit.Age * 2.5f, 1.f))), EFont::Sign, 46, Hit.People ? Mustard : Cream, EAlign::Center, 7);
	}
	if (!T->IsAiming() || T->HasFloats()) return;
	const int32 Slot = T->HeldSlot();
	const FVector At = T->Spot(), From = T->Hand();
	const FLinearColor C = T->IsBlocked() ? Red : ItemColor(Slot);
	// The ring lies on the ground, also on a slope.
	const float R = AItemThrower::RingOf(Slot) * 100.f;
	constexpr int32 Corners = 56;
	TArray<FVector2f> Rim; bool bAll = true;
	const auto Flush = [&] { if (Rim.Num() > 1) { P.Line(Rim, Ink.CopyWithNewOpacity(.7f), 13.f); P.Line(Rim, C, 7.f); } };
	TArray<FVector2f> Whole;
	for (int32 k = 0; k <= Corners; ++k)
	{
		const float A = k * 2.f * PI / Corners;
		const FVector2f G = FVector2f(At.X, At.Y) + FVector2f(FMath::Cos(A), FMath::Sin(A)) * R;
		FVector2f O;
		if (Project(FVector(G.X, G.Y, FMath::Clamp(T->Height(G, At.Z), At.Z - .5f * R, At.Z + .5f * R) + 12.f), O)) { Rim.Add(O); Whole.Add(O); }
		else { bAll = false; Flush(); Rim.Reset(); }
	}
	if (bAll) P.Shape(Whole, C.CopyWithNewOpacity(.16f));
	Flush();
	// A thin column in the middle, so it shows over people's heads.
	FVector2f Foot, Top;
	if (Project(At + FVector(0, 0, 10), Foot) && Project(At + FVector(0, 0, 600), Top))
	{
		const TArray<FVector2f> Column = { Foot, Top };
		P.Line(Column, Ink.CopyWithNewOpacity(.45f), 11.f); P.Line(Column, C.CopyWithNewOpacity(.9f), 6.f);
		P.Circle(Top, 11.f, C, 4.f, Ink); P.Circle(Foot, 7.f, C, 3.f, Ink);
	}
	// The way through the air, in dots
	const float Arch = T->ArchTo(At);
	for (int32 k = 1; k < 16; ++k)
	{
		const float A = k / 16.f;
		FVector2f O;
		if (Project(FMath::Lerp(From, At, A) + FVector(0, 0, Arch * 4.f * A * (1.f - A)), O)) { P.Circle(O, 7.5f - 3.f * A, Ink.CopyWithNewOpacity(.6f)); P.Circle(O, 5.5f - 3.f * A, Cream); }
	}
}

void SRoundScreens::WeaponCorner(const FPainter& P) const
{
	FLootScreen::Slots(P, *Round, W, H, Now);
	Evolved(P);
	Fixing(P);
	RaceSign(P);
}

void SRoundScreens::Evolved(const FPainter& P) const
{
	// A weapon has learned its trick: its new name flies in above the slots, and the game goes on.
	const FRoundNews& News = Round->News;
	const float T = float(Round->Crowd()->Clock() - News.Evolved);
	const FEvolution* Trick = T >= 0.f && T < 4.f ? FLoadout::Evolution(News.EvolvedWhat) : nullptr;
	if (const FWeaponInfo* Info = Trick ? Round->Arms()->Load.Weapon(News.EvolvedWhat) : nullptr)
	{
		const FString Name = Trick->DisplayName + (Trick->DisplayName.EndsWith(TEXT("!")) ? TEXT("") : TEXT("!")), Whose = Info->DisplayName + TEXT(" has learned a new trick");
		const float Wide = FMath::Max(Measure(Name, Font(EFont::Sign, 46)).X, Measure(Whose, Font(EFont::Bold, 28)).X) + 166.f;
		LearnedWide = Wide;
		const float Above = !Round->IsOver() && AItemThrower::bInGame && Round->Items() ? 142.f + TallyHigh() : 0.f;
		float Angle; const float Sc = Slam(T / .32f, Angle);
		const FPainter G = P.Group({ W - 28.f - Wide, H - 28.f - 178.f - 18.f - 126.f - Above }, { Wide, 126 }, Sc, Angle, { 1.f, 1.f }).Faded(FMath::Clamp((4.f - T) * 4.f, 0.f, 1.f));
		G.Plate(EPlate::Navy, { 0, 0 }, { Wide, 126 });
		const FVector2f Mid(74, 63);
		FLootScreen::TrickRing(G, Mid, 42.f + 3.f * FMath::Sin(Now * 9.0));
		G.Image(FLootScreen::Icon(News.EvolvedWhat), Mid - FVector2f(42, 42), { 84, 84 });
		G.Text(Name, { 136, 14 }, EFont::Sign, 46, Hex(0xD3AEFF));
		G.Text(Whose, { 136, 74 }, EFont::Bold, 28);
		P.Layer = G.Layer;
	}
}

void SRoundScreens::Fixing(const FPainter& P) const
{
	if (Round->RepairProgress() > 0.f) Underway(P, TEXT("Fixing your car"), (1.f - Round->RepairProgress()) * Round->RepairSeconds(), Round->RepairProgress());
}

void SRoundScreens::Underway(const FPainter& P, const FString& What, float SecondsLeft, float Share) const
{
	const FVector2f R(W * .5f - 320, H - 64 - 128);
	P.Plate(EPlate::Teal, R, { 640, 128 });
	P.Text(What, R + FVector2f(30, 20), EFont::Sign, FMath::Min(36.f, 36.f * 490.f / FMath::Max(Measure(What, Font(EFont::Sign, 36)).X, 1.f)));
	P.Text(FString::Printf(TEXT("%d s"), FMath::CeilToInt(SecondsLeft)), R + FVector2f(610, 20), EFont::Black, 40, Cream, EAlign::Right);
	P.Bar(R + FVector2f(30, 72), { 580, 34 }, Share, Mustard, 9, true);
}

void SRoundScreens::RaceSign(const FPainter& P) const
{
	const UMapGate* Gate = UMapGate::Get(Round->GetWorld());
	const SMenuScreens* Menu = Owner->Menu();
	if (!Gate || !Menu || Gate->Sign() < .01f || Round->RepairProgress() > 0.f) return;
	SMenuScreens::FRaceOffer O = Menu->OfferRace();
	const FKey Shortcut = SMenuScreens::RaceKey(P.bPad);
	if (O.bOpen && !Shortcut.IsValid())
	{
		O.bOpen = false;
		O.Line = TEXT("No free button. Pick the race on the map.");
	}
	const FString Label = O.bOpen ? FGameSettings::Label(Shortcut) : FString();
	const FKeyName K{ *Label, *Label };
	const float KW = O.bOpen ? FPainter::KeyWidth(K, P.bPad) + 18.f : 0.f;
	const float Wide = FMath::Max(KW + Measure(O.Title, Font(EFont::Sign, 38)).X, Measure(O.Line, Font(EFont::ExtraBold, 28)).X * 1.04f) + 60.f;
	const FPainter Q = P.Faded(Gate->Sign());
	const FVector2f A((W - Wide) * .5f, H - 64 - 124);
	RaceSignAt = A; RaceSignSize = { Wide, 124 }; RaceSignSeen = Now; bRaceHasIt = true;
	Q.Plate(O.bOpen ? EPlate::Teal : EPlate::Navy, A, { Wide, 124 });
	if (O.bOpen) Q.Key(K, A + FVector2f(30, 17));
	Q.Text(O.Title, A + FVector2f(30 + KW, 15), EFont::Sign, 38, Mustard);
	Q.Text(O.Line, A + FVector2f(30, 74), EFont::ExtraBold, 28);
	P.Layer = Q.Layer;
}

/** It stands where the race's sign does, which goes first, and the arrows make the same room for it. */
void SRoundScreens::TutorialTip(const FPainter& P) const
{
	if ((bRaceHasIt && RaceSignSeen == Now) || Round->RepairProgress() > 0.f || Round->IsOver()) return;
	const FTutorial::ETip Tip = Tutorial.Now(*Round, Now);
	if (Tip == FTutorial::ETip::None) return;
	constexpr float Px = 38.f, Most = 720.f;
	EAct About = EAct::Build;
	const FKeyName K = FTutorial::Button(Tip, About) ? HintFor(About) : FKeyName{ TEXT(""), TEXT("") };
	const float RawKW = *(P.bPad ? K.Pad : K.Key) ? FPainter::KeyWidth(K, P.bPad) : 0.f;
	const float KW = RawKW > 0.f ? RawKW + 18.f : 0.f;
	const FString S = FTutorial::Text(Tip);
	const float Room = FMath::Min(Measure(S, Font(EFont::Bold, Px)).X + 4.f, Most - KW);
	const float High = 74.f + P.Faded(0.f).Wrapped(S, { 0, 0 }, Room, EFont::Bold, Px), Wide = FMath::Max(KW + Room, 200.f) + 60.f;
	const FVector2f A((W - Wide) * .5f, H - 64 - High);
	RaceSignAt = A; RaceSignSize = { Wide, High }; RaceSignSeen = Now; bRaceHasIt = false;
	P.Plate(EPlate::Teal, A, { Wide, High });
	P.Text(TEXT("Tutorial"), A + FVector2f(30, 14), EFont::Sign, 26, Mustard);
	if (KW > 0.f) P.Key(K, A + FVector2f(30, 54));
	P.Wrapped(S, A + FVector2f(30 + KW, 52), Room, EFont::Bold, Px);
}

/** What is where in this picture, for everything that floats over the world. */
SignRoom::FArrows SRoundScreens::MakeRoom() const
{
	SignRoom::FArrows Room;
	Room.Wide = W; Room.High = H; Room.bFew = FCalmScreen::IsOn(); Room.Top = SignsWere;
	// Few signs are smaller, and so is the room they need in the corners.
	Room.K = Room.bFew ? FCalmScreen::Size : 1.f;
	if (HasCall() && !IsArrival()) Room.Call = 34.f + FMath::Max(Measure(CallText(), Font(EFont::Sign, 68, 7)).X, Measure(Round->News.TrickWorth, Font(EFont::Black, 40, 5)).X) * CallSize + 20.f;
	Room.Learned = LearnedWide;
	if (Fingers::Used()) { const float Px = FMath::Max(Owner->ViewScale(), .01f); Room.SafeLeft = Fingers::Safe().Left / Px; Room.SafeRight = Fingers::Safe().Right / Px; }
	// The things to throw stand on the loadout. With few signs they come and go, and sit lower while the weapons take less room, see DriveCalm.
	if (Round->Items() && AItemThrower::bInGame && !FSpeedLab::bHideHudItems && (!Room.bFew || Signs.Shown(FCalmScreen::Throws) > .01f)) 
	{
		const bool bSmall = Room.bFew;
		const float Up = !bSmall || Signs.IsPeeking() ? 0.f : 178.f - 90.f * Signs.Room(FCalmScreen::Weapons);
		// In pixels of the small sheet, on which the pictures are bigger than everything else
		Room.Items = bSmall ? (ItemsTop + 8.f - ItemsDown(Up)) * ItemsBigger : ItemsTop + 8.f;
		Room.ItemsWide = 356.f * (bSmall ? ItemsBigger : 1.f);
		// The count is at full size either way, and a learned trick stands above it.
		if (TallyWide > 0.f) { Room.Tally = (28.f + TallyWide) / Room.K; Room.TallyTop = Room.Items + TallyHigh() / Room.K; }
		Room.LearnedTop = FMath::Max(490.f, Room.Items + TallyHigh() / Room.K + 140.f);
	}
	Room.bTold = NoteLow > 0.f; Room.bLeaks = Round->TankLook() >= 2;
	Room.bRecord = Round->IsEndless() && (!Room.bFew || Round->GetPhase() == ERoundPhase::Ready || Signs.IsPeeking());
	// The sign is drawn before the arrows, so this frame's place is known. With few signs the whole sheet shrinks towards the bottom middle, and the sign with it.
	Room.bGate = RaceSignSeen == Now && UMapGate::bArrowsMakeRoom;
	Room.GateAt = FVector2f(W * .5f + (RaceSignAt.X - W * .5f) * Room.K, H - (H - RaceSignAt.Y) * Room.K); Room.GateSize = RaceSignSize * Room.K;
	return Room;
}

/** The words of a call. Some bring their own exclamation mark. */
FString SRoundScreens::CallText() const { const FString S = Round->News.TrickText.ToUpper(); return S.EndsWith(TEXT("!")) ? S : S + TEXT("!"); }

// The V points at a moving target. A chest on the ground has a timer instead.
// Screen pixels keep the prize legible even when the entire map fits in the build view.
void SRoundScreens::CarrierTags(const FPainter& P, TArray<FBox2f>* BuildBoxes) const
{
	if (!ALootField::bShowCarriers) return;
	const bool bBuild = Round->IsBuilding();
	const float Radius = bBuild ? 20.f : 27.f;
	for (const FSurfer& S : Round->Crowd()->Surfers)
	{
		if (!S.bChestCarrier || S.bDead || S.bOurs) continue;
		FVector2f Tip;
		if (!Project(S.Pos + FVector(0, 0, bBuild ? 100 : S.Info->bBoss ? 880 : 460), Tip)) continue;
		if (Tip.X < 0 || Tip.X > W || Tip.Y < 0 || Tip.Y > H) continue;
		// It belongs above him, but not on a sign.
		if (!bBuild && !SignRoom::Beside(Tip, Radius + 6.f, 2.f * Radius + 27.f, 6.f, ChestTagBoxes, FVector2f(W, H), 260.f, Tip)) continue;
		const FVector2f At = Tip - FVector2f(0.f, Radius + 18.f + 3.f * Beat(Now * 4.));
		const TArray<FVector2f> Arrow = { Tip - FVector2f(13, 11), Tip, Tip + FVector2f(13, -11) };
		if (!bBuild)
		{
			const FBox2f Badge(At - FVector2f(Radius + 6.f, Radius + 6.f), Tip + FVector2f(Radius + 6.f, 6.f));
			ChestTagBoxes.Add(Badge);
			if (S.Info->bBoss) MarkedBosses.Add(S.Id);
		}
		// Reserve the whole bob so nearby tower buttons do not move up and down with it.
		if (BuildBoxes) BuildBoxes->Add(FBox2f(Tip - FVector2f(Radius + 6.f, 2.f * Radius + 27.f), Tip + FVector2f(Radius + 6.f, 6.f)));
		P.Line(Arrow, Ink, 12.f);
		P.Line(Arrow, Mustard, 6.f);
		P.Circle(At, Radius + 4.f, Ink);
		P.Circle(At, Radius, Mustard);
		P.Image(TEXT("chest"), At - FVector2f(Radius, Radius), { 2.f * Radius, 2.f * Radius });
	}
}

FVector2f SRoundScreens::Glided(FIntPoint Key, FVector2f To, float Half, float Above, float Below) const
{
	float Size = 1.f, Turn = 0.f;
	const FVector2f At = TagGlide.Move(Key, To, Size, Turn, Now);
	const FBox2f Mine(At - FVector2f(Half, Above), At + FVector2f(Half, Below));
	if (!SignsCovered.ContainsByPredicate([&](const FBox2f& Sign) { return SignRoom::Touch(Mine, Sign); })) return At;
	TagGlide.Arrive(Key);
	return To;
}

void SRoundScreens::ChestTags(const FPainter& P) const
{
	const APlayerCameraManager* Camera0 = Eyes() ? Eyes()->PlayerCameraManager.Get() : nullptr;
	const FVector Eye = Camera0 ? Camera0->GetCameraLocation() : FVector::ZeroVector;
	// The closest ones first: they keep their place, and the others make way.
	SignRoom::FArrows Room = MakeRoom();
	Room.Placed = ChestTagBoxes;
	if (bHelpCovers) Room.TagMost = 460.f;
	const FLens& L = Lens.GetValue();
	const EdgeGuide::FView Camera{ L.Matrix, Eye, Round->Car()->GetActorLocation(), 0. };
	TArray<const FChest*> Order;
	for (const FChest& Box : Round->Loot()->Chests()) Order.Add(&Box);
	Order.StableSort([&Eye](const FChest& A, const FChest& B) { return FVector::DistSquared(A.At, Eye) < FVector::DistSquared(B.At, Eye); });
	int32 Tagged = 0;
	for (const FChest* Box : Order)
	{
		if (Tagged >= MostChestTags) break;
		const FChest& C = *Box;
		FVector2f S;
		if (C.bLeaving || !C.bLanded) continue;
		const auto Body = EdgeGuide::Chest(C.At, C.bGold);
		if (!L.bOk || !Camera.InPicture(Body)) continue;
		if (!Project(C.At + FVector(0, 0, 330), S) || S.Y < 0.f || S.Y > H || S.X < 0.f || S.X > W)
		{
			if (!Project(C.At + FVector(0, 0, Body.Tall * .5f), S)) continue;
		}
		++Tagged;
		const float Left = Round->Loot()->SecondsLeft(C), Size = FMath::Clamp(60.f * 6000.f / FMath::Max(float(FVector::Dist(C.At, Eye)), 1.f), 44.f, 74.f) * (FCalmScreen::IsOn() ? .8f : 1.f);
		const bool bHurry = Left < 10.f;
		const float Hop = bHurry ? FMath::Abs(FMath::Sin(Now * 7.0)) * 10.f : 3.f * FMath::Sin(Now * 3.0);
		// Under the signs at the top, not on them.
		if (FMath::Abs(S.X - W * .5f) < SignsWere.X + Size * .5f + 8.f) S.Y = FMath::Max(S.Y, SignsWere.Y + Size * .5f + 22.f);
		const FString Says = ChestTimer(C.bGold, Left);
		if (FVector2f Free; Room.Tag(S, FMath::Max(Size * .5f + 4.f, Measure(Says, Font(EFont::Black, 28)).X * .5f + 6.f), Size * .5f + 14.f, Size * .5f + 36.f, Free, true))
		{
			// To another place beside a sign it glides.
			S = Glided({ 0, EdgeGuide::PlaceId(C.At) }, Free, Size * .5f + 4.f, Size * .5f + 14.f, Size * .5f + 36.f);
		}
		else
		{
			// Full timer didn't fit. A small prize still belongs here, never at the edge.
			if (Room.Tag(S, 16.f, 16.f, 16.f, Free, true))
			{
				P.Circle(Free, 16.f, Ink); P.Circle(Free, 13.f, (FCalmScreen::bGoldChests || C.bGold) ? Mustard : Purple);
				P.Image(TEXT("chest"), Free - FVector2f(11, 11), { 22, 22 });
			}
			continue;
		}
		const FVector2f At(S.X, S.Y - Hop);
		P.Circle(At, Size * .5f + 4.f, Ink); P.Circle(At, Size * .5f, (FCalmScreen::bGoldChests || C.bGold) ? Mustard : Purple);
		// The rim runs down with the time.
		TArray<FVector2f> Rim; const float Share = Left / FMath::Max(C.Stay, 1.f);
		for (int32 k = 0; k <= FMath::RoundToInt(28 * Share); ++k) { const float A = -PI * .5f + k * 2.f * PI / 28.f; Rim.Add(At + FVector2f(FMath::Cos(A), FMath::Sin(A)) * (Size * .5f + 1.f)); }
		P.Line(Rim, Cream, 6.f);
		P.Image(TEXT("chest"), At - FVector2f(Size, Size) * .42f, { Size * .84f, Size * .84f });
		P.Text(Says, At + FVector2f(0, Size * .5f - 2.f), EFont::Black, 28, bHurry ? Mustard : Cream, EAlign::Center, 5);
	}
	ChestTagBoxes = Room.Placed;
}

/** The sign of a free special square nearby, small, over its place. One with a tower needs none: the color around its feet says enough. */
void SRoundScreens::SquareTags(const FPainter& P) const
{
	if (!TowerSquares::bWhileDriving || !Round->Car()) return;
	const APlayerCameraManager* Camera0 = Eyes() ? Eyes()->PlayerCameraManager.Get() : nullptr;
	const FVector Eye = Camera0 ? Camera0->GetCameraLocation() : FVector::ZeroVector;
	const FVector Look = Camera0 ? Camera0->GetCameraRotation().Vector() : FVector::ForwardVector;
	const float From = TowerSquares::SignsFrom * 100.f;
	SignRoom::FArrows Room = MakeRoom();
	Room.Placed = ChestTagBoxes;
	for (int32 i = 0; i < Round->Map().OwnSites; ++i)
	{
		const FTowerSite& Site = Round->Map().Sites[i];
		const int32 Kind = TowerSquares::Of(Site);
		const float Far = float(FVector::Dist2D(Site.Where, Round->Car()->GetActorLocation()));
		FVector2f S;
		if (Kind == TowerSquares::None || Far > From || Round->TowerAt(i) || ((Site.Where - Eye) | Look) < 0. ||
			!Project(Site.Where, S) || S.X < 40 || S.X > W - 40 || S.Y < 0 || S.Y > H + 60) continue;
		// Anchor to the visible ground. A fixed height in world space used to throw a
		// close sign off the top of the screen while the player could still see its ring.
		S.Y = FMath::Max(38.f, S.Y - 52.f);
		const float R = FMath::GetMappedRangeValueClamped(FVector2f(1500.f, From), FVector2f(30.f, 17.f), Far);
		// Chests come first. Without room of its own it stays away.
		if (FVector2f Free; Room.Tag(S, R + 4.f, R + 4.f, R + 4.f, Free, true))
		{
			const FPainter Icon = P.Faded(FMath::Clamp((From - Far) / 1500.f, 0.f, 1.f));
			TowerSquares::Draw(Icon, Kind, Free, R);
			P.Layer = Icon.Layer;
		}
	}
}

void SRoundScreens::Edges(const FPainter& P) const
{
	struct FEdge { float Angle; const TCHAR* Piece; FString Icon; int32 Count; FString Word; int32 Rank; bool bHit; FVector2f Place; float Alpha = 1.f; bool bBoss = false; FIntPoint Key = FIntPoint(0, 0); };
	TArray<FEdge> List;
	const APlayerCameraManager* Camera0 = Eyes() ? Eyes()->PlayerCameraManager.Get() : nullptr;
	const FVector Eye = Camera0 ? Camera0->GetCameraLocation() : FVector::ZeroVector;
	const float View = Camera0 ? Camera0->GetCameraRotation().Yaw : 0.f;
	const FVector Car = Round->Car()->GetActorLocation();
	const FLens& L = Lens.GetValue();
	if (!L.bOk) return;
	const EdgeGuide::FView Camera{ L.Matrix, Eye, Car, View };
	EdgeHistory.Begin();
	enum { Tank, Boss, Tower, Asleep, Home, Prize, Runaway, Dustin, Group };
	const auto Point = [&](FIntPoint Key, const FSeeCar::FBody& Body, const TCHAR* Piece, const TCHAR* Icon, int32 Count, const FString& Word, int32 Rank, bool bHit)
	{
		const bool bBoss = Key.X == Boss;
		const FVector& To = Body.At;
		float Angle;
		if (!Camera.Arrow(Body, EdgeHistory, Key, Angle)) return;
		List.Add({ float(FRotator::ClampAxis(Angle)), Piece, Icon, Count, Word, Rank, bHit, FVector2f(float(To.X), float(To.Y)), 1.f, bBoss, Key });
	};
	const double Clock = Round->Crowd()->Clock();
	const auto TankBody = EdgeGuide::Body(FVector(Round->Map().Tank.X, Round->Map().Tank.Y, 0), 800, 2100);
	if (const int32 N = FCrowdArrow::AtTank(*Round->Crowd()))
		Point({ Tank, 0 }, TankBody, TEXT("edge-hit"), TEXT("enemy-surfer"), N, TEXT("Hitting tank"), 0, true);
	// Keep the one dedicated boss slot. A visible first boss mustn't hide the next off-screen one.
	const int32 BossSlot = List.Num();
	int32 NextBossId = INDEX_NONE;
	bool bBossSeen = MarkedBosses.Num() > 0;
	for (const int32 Index : Round->Crowd()->BossIndices())
	{
		const TArray<FSurfer>& All = Round->Crowd()->Surfers;
		if (!All.IsValidIndex(Index)) continue;
		const FSurfer& Big = All[Index];
		if (Big.bDead || !Big.Info->bBoss || Big.bOurs || MarkedBosses.Contains(Big.Id)) continue;
		const auto Body = FSeeCar::BodyOf(Big);
		const int32 Before = List.Num();
		Point({ Boss, Big.Id }, Body, TEXT("edge-hit"), EnemyIcon(Big.Info->Name), 0, TEXT("Boss"), 0, true);
		if (List.Num() > Before)
		{
			// Don't abandon the boss being followed when another one leaves the picture.
			if (Before == BossSlot || Big.Id == GuidedBoss) NextBossId = Big.Id;
			if (Before != BossSlot)
			{
				if (Big.Id == GuidedBoss) List[BossSlot] = List.Last();
				List.SetNum(Before);
			}
			continue;
		}
		bBossSeen = true;
		// A small face stays above a distant boss even through terrain. A carrier badge or close-up face already does this job. Once he is big enough to be known by himself, it fades out.
		FVector2f Spot, Foot;
		if (!Project(Body.At, Foot) || !Project(Body.At + FVector(0, 0, Body.Tall), Spot)) continue;
		const float Alpha = 1.f - FMath::SmoothStep(60.f, 90.f, FMath::Abs(Foot.Y - Spot.Y));
		Spot.Y -= 26.f;
		// Somebody very far away stands at the horizon, close to the upper edge, and his head may be above it.
		Spot = FVector2f(FMath::Clamp(Spot.X, 21.f, W - 21.f), FMath::Clamp(Spot.Y, 21.f, H - 21.f));
		if (Alpha > .02f)
		{
			// Behind a sign he can't be seen at all, so there the face comes out beside it.
			if (!SignRoom::Beside(Spot, 21.f, 21.f, 21.f, ChestTagBoxes, FVector2f(W, H), 450.f, Spot)) continue;
			ChestTagBoxes.Add(FBox2f(Spot - FVector2f(21, 21), Spot + FVector2f(21, 21)));
			Spot = Glided({ 1, Big.Id }, Spot, 21.f, 21.f, 21.f);
			const FPainter Q = P.Faded(Alpha);
			Q.Circle(Spot, 18.f, Red, 3.f, Ink); Q.Image(EnemyIcon(Big.Info->Name), Spot - FVector2f(15, 15), { 30, 30 });
			P.Layer = Q.Layer;
		}
	}
	// Looking back is a glance at who is there. With one boss in the picture, no arrow to another one.
	if (bBossSeen && List.Num() > BossSlot && Round->Car()->View.IsBehind()) { List.SetNum(BossSlot); NextBossId = INDEX_NONE; }
	GuidedBoss = NextBossId;
	if (FCrowdArrow::RecentHit(Clock, Round->News.TowerHit))
		if (const ATowerActor* T = Round->Tower(Round->News.TowerHitIndex); T && !T->IsKnockedOut())
			Point({ Tower, Round->News.TowerHitIndex }, EdgeGuide::Body(T->GetActorLocation(), 250, 600), TEXT("edge-hit"), TEXT("enemy-surfer"), 0, TEXT("Hitting tower"), 1, true);
	for (const FFarNews& F : Round->Crowd()->Special.FarAway())
		if (F.Who == "Lullaby") Point({ Asleep, EdgeGuide::PlaceId(F.At) }, EdgeGuide::Body(F.At, 250, 600), TEXT("edge-warn"), EnemyIcon(F.Who), 0, F.Word, 1, false);
	if (Owner.IsValid() && Round->CarHealth() <= Round->CarMax() * .3f && Round->RepairWait() <= 0.f) Point({ Home, 0 }, TankBody, TEXT("edge-home"), *FChallenges::Icon(Round->DriverName(), true), 0, TEXT("Repairs"), 1, false);
	const int32 ToChest = FCalmScreen::IsOn() ? 4 : 2;
	if (const FChest* Best = ChestChoice.Pick(Round->Loot()->Chests(), Car))
		Point({ Prize, EdgeGuide::PlaceId(Best->At) }, EdgeGuide::Chest(Best->At, Best->bGold), (FCalmScreen::bGoldChests || Best->bGold) ? TEXT("edge-warn") : TEXT("edge-loot"), TEXT("chest"), 0, ChestTimer(Best->bGold, Round->Loot()->SecondsLeft(*Best)), ToChest, false);
	if (FVector Runner; ASurprises::Arrow(Round, Runner)) Point({ Runaway, 0 }, EdgeGuide::Chest(Runner, false), FCalmScreen::bGoldChests ? TEXT("edge-warn") : TEXT("edge-loot"), TEXT("chest"), 0, ASurprises::ArrowText(Round), ToChest, false);
	if (const ASurprises* S = ASurprises::Of(Round); S && FDustin::bArrow && S->Dustin.IsWaiting())
		Point({ Dustin, 0 }, EdgeGuide::Body(S->Dustin.Where(), 150, 300), TEXT("edge-loot"), DustinIcon(), 0, FString::Printf(TEXT("%d s"), FMath::CeilToInt(S->Dustin.SecondsLeft())), ToChest, false);
	if (const int32 Known = List.Num(); ToCrowd.Shown() > 0.f && FCrowdArrow::CanSearch(*Round))
	{
		const FVector2f XY = ToCrowd.At();
		Point({ Group, 0 }, EdgeGuide::Body(FVector(XY.X, XY.Y, Round->Crowd()->Grid.HeightAt(XY)), 100, 220), TEXT("edge-warn"), TEXT("enemy-surfer"), ToCrowd.Count(), FString(), 3, false);
		if (List.Num() > Known) List.Last().Alpha = ToCrowd.Shown();
	}
	for (const FArrowTo& To : MoreArrows) Point(To.Key, EdgeGuide::Body(To.At, To.Half, To.Tall), To.Piece, *To.Icon, 0, To.Word, To.Rank, false);
	List.StableSort([](const FEdge& A, const FEdge& B) { return A.Rank != B.Rank ? A.Rank < B.Rank : A.Count > B.Count; });
	TArray<FEdge> Shown;
	FCalmScreen::FEdgeRoom Slots(FCalmScreen::IsOn() ? FCalmScreen::Arrows : 2);
	for (FEdge& E : List)
	{
		// Two that say the same become one. A number belongs to the crowd it counts and never moves to a chest or a boss: those get arrows of their own, side by side.
		FEdge* Close = Shown.FindByPredicate([&](const FEdge& O) { return O.bBoss == E.bBoss && FMath::Abs(FMath::FindDeltaAngleDegrees(O.Angle, E.Angle)) < 20.f && (O.Icon == E.Icon || FVector2f::Distance(O.Place, E.Place) < 100.f); });
		if (Close) { if (Close->Word.IsEmpty() && E.Word.IsEmpty()) Close->Count = FMath::Max(Close->Count, E.Count); continue; }
		if (Slots.Take(E.bBoss)) Shown.Add(E);
	}
	SignRoom::FArrows Room = MakeRoom();
	const float K = Room.K;
	Room.Placed = ChestTagBoxes;
	const bool bSign = RaceSignSeen == Now;
	ArrowsDrawn = ArrowsOnSign = WordsDrawn = WordsOnSigns = 0;
	for (const FEdge& E : Shown)
	{
		// How far it reaches with its words. They stand above an arrow that points down, and below every other one.
		const bool bUp = E.Angle > 120 && E.Angle < 240, bTouch = Fingers::Used();
		bool bSays = !E.Word.IsEmpty();
		// On a phone the arrow may be small, but what stands on it has to be read at arm's length: 11 points. So the words need more room there than the arrow's own size says.
		const float Small = K * (E.Angle == 180.f ? .75f : 1.f), WordPx = bTouch ? FMath::Max(26.f, 28.f / FMath::Max(Small, .2f)) : 26.f, Grown = bTouch ? (WordPx - 26.f) * 1.3f : 0.f;
		const float Half = bSays ? FMath::Max(92.f, Measure(E.Word, Font(EFont::Black, WordPx)).X * .5f + 6.f) : 92.f;
		FVector2f Place;
		if (!Room.Put(E.Angle, Half * K, (bUp && bSays ? 114.f + Grown : 92.f) * K, (!bUp && bSays ? 104.f + Grown : 92.f) * K, Place, true))
		{
			// No room for the words beside buttons, stick, signs and map: then the arrow alone still shows where.
			if (!bTouch || !bSays || !Room.Put(E.Angle, 92.f * K, 92.f * K, 92.f * K, Place, true)) continue;
			bSays = false;
		}
		// Below the car it is smaller, and to another place it glides.
		float Size = E.Angle == 180.f ? .75f : 1.f, Turn = E.Angle;
		Place = EdgeGlide.Move(E.Key, Place, Size, Turn, Now);
		const float X = Place.X, Y = Place.Y;
		++ArrowsDrawn; ArrowsOnSign += bSign && Room.OnGate(X, Y);
		if (bTouch && bSays)
		{
			// For the test: does a word lie on a button, the stick, a sign or the map?
			const float By = K * Size, Wd = Measure(E.Word, Font(EFont::Black, WordPx)).X * By * .5f, Y0 = Y + (bUp ? -110.f - (WordPx - 26.f) * 1.2f : 66.f) * By;
			const FBox2f Words(FVector2f(X - Wd, Y0), FVector2f(X + Wd, Y0 + WordPx * 1.2f * By));
			++WordsDrawn; WordsOnSigns += SignsCovered.ContainsByPredicate([&Words](const FBox2f& Other) { return Other.Intersect(Words); });
		}
		const float Pulse = E.bHit ? 1.f + .07f * Beat(Now * 14.0) : 1.f;
		const FPainter Q = P.Group({ X, Y }, { 0, 0 }, K * Size).Faded(E.Alpha);
		const auto Readable = [By = K * Size](float Px) { return Fingers::Used() ? FMath::Max(Px, 28.f / FMath::Max(By, .2f)) : Px; };
		const FVector2f C(0, 0);
		Q.Piece(E.Piece, C - FVector2f(89, 89) * Pulse, FVector2f(178, 178) * Pulse, FLinearColor::White, Turn);
		Q.Image(E.Icon, C - FVector2f(39, 41), { 78, 78 });
		if (E.Count > 0)
		{
			const FString S = FString::FromInt(E.Count);
			const float Px = Readable(34.f), Wd = Measure(S, Font(EFont::Black, Px)).X + 22, Tall = Px * 1.24f;
			const FVector2f N = C + FVector2f(-Wd * .5f, bUp ? -35 - Tall : 23);
			Q.Outlined(N, { Wd, Tall }, Ink, 9, 3, Cream);
			Q.Text(S, N + FVector2f(Wd * .5f, 0), EFont::Black, Px, Cream, EAlign::Center);
		}
		if (const float Px = Readable(26.f); bSays) Q.Text(E.Word, C + FVector2f(0, bUp ? -110 - (Px - 26.f) * 1.2f : 66), EFont::Black, Px, Cream, EAlign::Center, 4);
		P.Layer = Q.Layer;
	}
}

const TCHAR* SRoundScreens::EnemyIcon(FName Enemy)
{
	static const TMap<FName, const TCHAR*> Icons = { { "SmallSurfer", TEXT("enemy-small") }, { "TowerBreaker", TEXT("enemy-breaker") }, { "CarHunter", TEXT("enemy-hunter") }, { "KiteSurfer", TEXT("enemy-flyer") }, { "CrowdCarrier", TEXT("enemy-carrier") }, { "SurfVan", TEXT("enemy-boss-van") }, { "BoardGiant", TEXT("enemy-boss") }, { "KiteCaptain", TEXT("enemy-boss-kite-captain") }, { "SharkRider", TEXT("enemy-boss-shark-rider") }, { "SurferKing", TEXT("enemy-boss-surfer-king") },
		{ "RedLightFred", TEXT("enemy-boss-red-light-fred") }, { "Lefty", TEXT("enemy-boss-lefty") }, { "RiggedRita", TEXT("enemy-boss-rigged-rita") }, { "PlanetGouda", TEXT("enemy-boss-planet-gouda") }, { "LordThermidor", TEXT("enemy-boss-lord-thermidor") }, { "CuckooKlaus", TEXT("enemy-boss-cuckoo-klaus") }, { "BigBrenda", TEXT("enemy-boss-big-brenda") }, { "ExcessBaggage", TEXT("enemy-boss-excess-baggage") },
		{ "RubberSurfer", TEXT("enemy-rubber") }, { "SurferLeader", TEXT("enemy-leader") }, { "ChainSurfer", TEXT("enemy-chain") }, { "SurferNoodles", TEXT("enemy-noodles") }, { "SurferKitchen", TEXT("enemy-tough") }, { "WorriedMum", TEXT("enemy-mum") }, { "MelonDad", TEXT("enemy-melon-dad") }, { "Twins", TEXT("enemy-twins") }, { "Builder", TEXT("enemy-builder") }, { "Lullaby", TEXT("enemy-lullaby") }, { "Beachcomber", TEXT("enemy-beachcomber") }, { "Sneak", TEXT("enemy-sneak") }, { "Hitchhiker", TEXT("enemy-hitchhiker") }, { "TireRoller", TEXT("enemy-tire-roller") }, { "BalloonSeller", TEXT("enemy-balloon-seller") } };
	const TCHAR* const* I = Icons.Find(Enemy);
	if (!I) return TEXT("enemy-surfer");
	// The giant stands in for bosses whose picture isn't there yet.
	static TMap<FName, bool> There;
	const bool* Has = There.Find(Enemy);
	if (!Has) Has = &There.Add(Enemy, FPackageName::DoesPackageExist(FString(TEXT("/Game/Art/Screens/")) + *I));
	return *Has || !FGameData::Get().Enemy(Enemy).bBoss ? *I : TEXT("enemy-boss");
}

TArray<TPair<FName, int32>> SRoundScreens::BossesIn(const TArray<FWaveInfo>& Waves)
{
	TArray<TPair<FName, int32>> Out;
	for (const FWaveInfo& W : Waves) for (const FWaveGroup& G : W.Groups) if (FGameData::Get().Enemy(G.Enemy).bBoss) Out.Add({ G.Enemy, W.Number });
	return Out;
}

float SRoundScreens::BossLine(const FPainter& P, FVector2f At, float Width, FName Boss, const FString& When)
{
	const FString Name = FGameData::Get().Table("enemies").Get(Boss).Text("DisplayName"), Tip = FGameData::Get().Table("boss_tips").Get(Boss).Text("Tip");
	P.Image(EnemyIcon(Boss), At, { 74, 74 });
	const float WW = Measure(When, Font(EFont::ExtraBold, 25)).X, Room = Width - 88 - WW - 16;
	P.Text(Name, At + FVector2f(88, 0), EFont::Sign, FMath::Min(28.f, 28.f * Room / FMath::Max(Measure(Name, Font(EFont::Sign, 28)).X, 1.f)), Mustard);
	P.Text(When, At + FVector2f(Width, 3), EFont::ExtraBold, 25, Cream, EAlign::Right);
	return FMath::Max(38.f + P.Wrapped(Tip, At + FVector2f(88, 38), Width - 88, EFont::Bold, 23, Cream, 1.1f), 76.f);
}

FString SRoundScreens::Many(FName Enemy)
{
	const FDataRow* R = FGameData::Get().Table("enemies").Find(Enemy);
	if (!R) return TEXT("Somebody");
	const FString& Name = R->Text("DisplayName");
	if (R->Text("Kind") == TEXT("Boss")) return Name;
	// Pluralize the surfer, not the armor or the pool noodles. "Surfer leader" still takes the s at the end.
	if (Name.StartsWith(TEXT("Surfer in ")) || Name.StartsWith(TEXT("Surfer with "))) return TEXT("Surfers") + Name.Mid(6);
	return Name.EndsWith(TEXT("s")) ? Name : Name + TEXT("s");
}

FString SRoundScreens::StoryIcon(const FWaveStory& S) const
{
	if (S.bTower) return TowerPicture(S.Best, 0, 0);
	return S.Best == "Ram" || S.Best == "Trick" ? FString(TEXT("buggy")) : FLootScreen::Icon(S.Best);
}

float SRoundScreens::NewEnemy(const FPainter& P, float Top) const
{
	const FWaveInfo* Info = Round->WaveInfo();
	const FName Who = Info ? Newcomers.Now(*Round, *Info, Now) : FName();
	// An enemy who is new goes first. The weapon's line waits for its turn.
	const FName Mine = Who.IsNone() ? Newcomers.Weapon(*Round) : FName();
	if (Who.IsNone() && Mine.IsNone()) return 0.f;
	constexpr float Wide = 640.f, High = 146.f;
	const FVector2f At((W - Wide) * .5f, Top);
	const FWeaponInfo* Tool = Mine.IsNone() ? nullptr : Round->Arms()->Load.Weapon(Mine);
	const FString Name = Mine.IsNone() ? FGameData::Get().Enemy(Who).DisplayName : Tool ? Tool->DisplayName : Mine.ToString();
	P.Plate(EPlate::Teal, At, { Wide, High });
	P.Image(Mine.IsNone() ? FString(EnemyIcon(Who)) : FString(FLootScreen::Icon(Mine)), At + FVector2f(20, 25), { 96, 96 });
	const float New = P.Text(TEXT("New:"), At + FVector2f(134, 15), EFont::Sign, 30) + 12.f;
	P.Text(Name, At + FVector2f(134 + New, 15), EFont::Sign, FMath::Min(30.f, 30.f * (Wide - 176.f - New) / FMath::Max(Measure(Name, Font(EFont::Sign, 30)).X, 1.f)), Mustard);
	P.Wrapped(Mine.IsNone() ? FNewcomers::Tip(Who) : FString(FNewcomers::WeaponTip()), At + FVector2f(134, 58), Wide - 156, EFont::Bold, 29, Cream, 1.1f);
	Reaches(Wide * .5f, Top + High);
	return High;
}

TArray<TPair<FName, int32>> SRoundScreens::WhoComes(const ARoundGame& Game, const FWaveInfo& Info)
{
	// Every kind that is coming, with how many. Bosses come alone, so they need no number.
	TArray<TPair<FName, int32>> Coming;
	for (const FWaveGroup& G : Game.Crowd()->Special.InWave(Info.Groups))
	{
		const int32 N = FGameData::Get().Enemy(G.Enemy).bBoss ? 0 : Game.HowMany(G, Info.Number);
		if (TPair<FName, int32>* Had = Coming.FindByPredicate([&](const TPair<FName, int32>& C) { return C.Key == G.Enemy; })) Had->Value += N; else Coming.Add({ G.Enemy, N });
	}
	// Three pictures are enough: bosses first, then whoever wasn't here before, then whoever is special, then the big crowd.
	const auto IsNew = [&](FName Enemy) { return !Game.AllWaves().ContainsByPredicate([&](const FWaveInfo& Old) { return Old.Number < Info.Number && Old.Groups.ContainsByPredicate([&](const FWaveGroup& G) { return G.Enemy == Enemy; }); }); };
	const auto Weight = [&](const TPair<FName, int32>& C) { return !C.Value ? 0 : C.Key == "Surfer" || C.Key == "SmallSurfer" ? 3 : IsNew(C.Key) ? 1 : 2; };
	Coming.StableSort([&](const TPair<FName, int32>& A, const TPair<FName, int32>& B) { return Weight(A) != Weight(B) ? Weight(A) < Weight(B) : A.Value > B.Value; });
	if (Coming.Num() > 3) Coming.SetNum(3);
	return Coming;
}

FString SRoundScreens::WaveWords(const ARoundGame& Game, const FWaveInfo& Info)
{
	const TArray<FWaveInfo>& All = Game.AllWaves();
	const FWaveInfo* Before = All.IsValidIndex(Info.Number - 2) ? &All[Info.Number - 2] : nullptr;
	const bool bOpens = Info.Number > 1 && Info.RoadsOpen > 1 && (!Before || Before->RoadsOpen < Info.RoadsOpen) && Game.Map().Roads.IsValidIndex(Info.RoadsOpen - 1);
	const FString Road = bOpens ? RoadOpens(Game.Map().Roads[Info.RoadsOpen - 1].DisplayName) : FString();
	return bOpens && !Info.Theme.IsEmpty() ? Road + TEXT(". ") + Info.Theme : bOpens ? Road : Info.Theme;
}

void SRoundScreens::Banner(const FPainter& P) const
{
	const FWaveInfo* Info = Round->WaveInfo();
	if (!Info) return;
	// On the move the corner says it, see WaveNotes.cpp. Only the big preview is left here, for whoever holds Tab or hasn't driven off yet.
	if (Round->GetPhase() != ERoundPhase::Ready || SignSize < .5f) return;
	const FKeyName KeyStart = HintFor(EAct::Wave);
	const int32 New = Info->Number > 1 && Info->RoadsOpen > 1 ? Info->RoadsOpen : 0;
	const FWaveInfo* Before = nullptr;
	const TArray<FWaveInfo>& All = Round->AllWaves();
	if (All.IsValidIndex(Info->Number - 2)) Before = &All[Info->Number - 2];
	const bool bOpens = New && (!Before || Before->RoadsOpen < New);
	// A road that opens and the wave's own line both get said.
	const bool bBoth = bOpens && !Info->Theme.IsEmpty();
	const auto RoadLine = [&](const FPainter& Q, FVector2f Mid, float Px, float Flag, float Room = 0.f)
	{
		const FString S = bOpens ? RoadOpens(Round->Map().Roads[New - 1].DisplayName) : Info->Theme;
		if (Room > 0.f) // a long line gets smaller letters instead of running off the sign
			if (const float Wide = Measure(S, Font(EFont::Sign, Px)).X, Free = Room - (bOpens ? Flag + 20 : 0); Wide > Free) { Mid.Y += Px * (1.f - Free / Wide) * .6f; Px *= Free / Wide; }
		const float TW = Measure(S, Font(EFont::Sign, Px)).X, All2 = TW + (bOpens ? Flag + 20 : 0);
		float X = Mid.X - All2 * .5f;
		if (bOpens) { const FVector2f C(X + Flag * .5f, Mid.Y + Px * .62f); Q.Circle(C, Flag * .5f + 8, Cream); Q.Circle(C, Flag * .5f + 4, Ink); Q.Circle(C, Flag * .5f, RoadTints[(New - 1) % 4]); Q.Text(FString::FromInt(New), C - FVector2f(0, Flag * .36f), EFont::Sign, Flag * .55f, Ink, EAlign::Center); X += Flag + 20; }
		Q.Text(S, { X, Mid.Y }, EFont::Sign, Px);
	};
	const TArray<FWaveGroup> Planned = Round->Crowd()->Special.InWave(Info->Groups);
	const TArray<TPair<FName, int32>> Coming = WhoComes(*Round, *Info);
	TMap<FName, TArray<int32>> Where;
	for (const FWaveGroup& G : Planned)
	{
		TArray<int32>& On = Where.FindOrAdd(G.Enemy);
		if (FGameData::Get().Enemy(G.Enemy).bFlies) continue; // they don't care about roads
		if (G.Road > 0) On.AddUnique(G.Road); else for (int32 r = 1; r <= Info->RoadsOpen; ++r) On.AddUnique(r);
		On.Sort();
	}
	const auto Chips = [&](const FPainter& Q, FVector2f At, float Icon, float Px, float Space, bool bMiddle)
	{
		float All3 = -Space;
		for (const auto& C : Coming) All3 += Icon + Space + (C.Value ? 8 + Measure(FString::Printf(TEXT("×%d"), C.Value), Font(EFont::Black, Px)).X : 0.f);
		float X = At.X - (bMiddle ? All3 * .5f : 0.f);
		for (const auto& C : Coming)
		{
			Q.Image(EnemyIcon(C.Key), { X, At.Y }, { Icon, Icon }); X += Icon;
			if (bRoadsShown && !bMiddle)
			{
				// On which roads: small numbered dots in the colours of the map.
				const TArray<int32>& On = Where.FindOrAdd(C.Key);
				const float R = Icon > 50.f ? 11.f : 8.f;
				for (int32 r = 0; r < On.Num(); ++r) { const FVector2f D(X - Icon * .5f + (r - (On.Num() - 1) * .5f) * R * 1.9f, At.Y + Icon - R * .4f); Q.Circle(D, R + 2.5f, Ink); Q.Circle(D, R, RoadTints[(On[r] - 1) % 4]); }
			}
			if (C.Value) X += 8 + Q.Text(FString::Printf(TEXT("×%d"), C.Value), { X + 8, At.Y + Icon * .5f - Px * .62f }, EFont::Black, Px);
			X += Space;
		}
		return All3;
	};
	if (Round->GetPhase() == ERoundPhase::Ready)
	{
		const bool bComes = FNonstop::Runs(*Round);
		const int32 In = FMath::CeilToInt(Round->Nonstop.Left());
		if (SignSize < .5f)
		{
			// One slim line under the tank's bar: the key, the wave and who is coming.
			const FPainter Q = P.Faded(1.f - SignSize * 2.f);
			const FString Name = bComes ? FString::Printf(TEXT("Wave %d in %d"), Info->Number, In) : FString::Printf(TEXT("Wave %d"), Info->Number);
			// The line keeps its width while it counts down.
			const float KW = FPainter::KeyWidth(KeyStart, P.bPad), NW = Measure(bComes ? FString::Printf(TEXT("Wave %d in 00"), Info->Number) : Name, Font(EFont::Sign, 28)).X;
			float CW = -16.f; for (const auto& C : Coming) CW += 40 + 16 + (C.Value ? 8 + Measure(FString::Printf(TEXT("×%d"), C.Value), Font(EFont::Black, 28)).X : 0.f);
			const float Flag = bOpens ? 48.f : 0.f, All4 = 18 + KW + 16 + NW + 20 + CW + Flag + 22;
			const FVector2f At(W * .5f - All4 * .5f, Round->TankLook() >= 2 ? 232.f : 160.f);
			Q.Plate(EPlate::Navy, At, { All4, 66 });
			Q.Key(KeyStart, At + FVector2f(18, 10));
			Q.Text(Name, At + FVector2f(34 + KW, 15), EFont::Sign, 28);
			Chips(Q, At + FVector2f(54 + KW + NW, 13), 40, 28, 16, false);
			if (bOpens) { const FVector2f C = At + FVector2f(All4 - 42, 33); Q.Circle(C, 19, Cream); Q.Circle(C, 15, RoadTints[(New - 1) % 4]); Q.Text(FString::FromInt(New), C - FVector2f(0, 14), EFont::Sign, 22, Ink, EAlign::Center); }
			P.Layer = Q.Layer;
			return;
		}
		const FPainter Q = P.Faded(SignSize * 2.f - 1.f);
		const FVector2f At(W * .5f - 280, 172);
		if (Round->Wave() == 0 && !Round->HasSetup())
		{
			// Before the first wave the plate has a second part: how hard, and which buggy.
			static const TCHAR* Cars[3] = { TEXT("New buggy"), TEXT("Today's buggy"), TEXT("Fully upgraded buggy") };
			const FKeyName K1{ TEXT("1"), TEXT("Left") }, K2{ TEXT("2"), TEXT("Right") };
			const FVector2f B = At + FVector2f(0, 238);
			Q.Plate(EPlate::Navy, B, { 560, 132 });
			const float A1 = Q.Key(K1, B + FVector2f(26, 16)), A2 = Q.Key(K2, B + FVector2f(26, 72));
			Q.Text(TEXT("Difficulty: ") + Round->DifficultyInfo().DisplayName, B + FVector2f(42 + A1, 19), EFont::Bold, 30);
			Q.Text(Cars[Round->Stage()], B + FVector2f(42 + A2, 75), EFont::Bold, 30);
		}
		const float Kinds = Coming.Num() > 1 ? 58.f : 0.f, More = Kinds + (bBoth ? 40.f : 0.f); // several kinds get a row of their own, and so does the wave's line under a road's name
		Q.Plate(EPlate::Navy, At, { 560, 226 + More });
		Q.Text(bComes ? FString::Printf(TEXT("Wave %d in %d"), Info->Number, In) : FString::Printf(TEXT("Wave %d is waiting"), Info->Number), At + FVector2f(26, 14), EFont::Sign, 38);
		const float Row = Chips(Q, At + FVector2f(26, 62), 62, Kinds > 0.f ? 34 : 38, 22, false);
		const float CW = Kinds > 0.f ? -96.f : Row - 70.f;
		// The theme starts right after the count and shrinks if it is long. A very long one gets two lines instead, because nobody reads letters half the size.
		const FString Theme = bOpens ? RoadOpens(Round->Map().Roads[New - 1].DisplayName) : Info->Theme;
		const float Room = 560.f - 96.f - CW - 52.f - (bOpens ? 60.f : 0.f), Px = FMath::Min(26.f, 26.f * Room / FMath::Max(Measure(Theme, Font(EFont::Sign, 26)).X, 1.f));
		int32 Cut = INDEX_NONE;
		if (!bOpens && Px < WaveLineTwo) for (int32 i = 1; i < Theme.Len() - 1; ++i) if (Theme[i] == TEXT(' ') && (Cut == INDEX_NONE || FMath::Abs(i * 2 - Theme.Len()) < FMath::Abs(Cut * 2 - Theme.Len()))) Cut = i;
		if (Cut != INDEX_NONE)
		{
			const FString Top = Theme.Left(Cut), Low = Theme.Mid(Cut + 1);
			const float Px2 = FMath::Min(22.f, 22.f * Room / FMath::Max3(Measure(Top, Font(EFont::Sign, 22)).X, Measure(Low, Font(EFont::Sign, 22)).X, 1.f));
			Q.Text(Top, At + FVector2f(96.f + CW + 26.f, 90.f + Kinds * 1.05f - Px2 * 1.05f), EFont::Sign, Px2);
			Q.Text(Low, At + FVector2f(96.f + CW + 26.f, 90.f + Kinds * 1.05f + Px2 * .05f), EFont::Sign, Px2);
		}
		else RoadLine(Q, At + FVector2f(96.f + CW + 26.f + (Measure(Theme, Font(EFont::Sign, Px)).X + (bOpens ? 60.f : 0.f)) * .5f, 90.f + Kinds * 1.05f - Px * .5f), Px, 40);
		if (bBoth) Q.Text(Info->Theme, At + FVector2f(26.f, 118.f + Kinds), EFont::Sign, FMath::Min(26.f, 26.f * 480.f / FMath::Max(Measure(Info->Theme, Font(EFont::Sign, 26)).X, 1.f)), Mustard);
		const float KW = Q.Key(KeyStart, At + FVector2f(26, 154 + More));
		Q.Text(TEXT("Bring them on"), At + FVector2f(42 + KW, 157 + More), EFont::Bold, 30);
		// The next boss is on the sign from the first wave on, so there is time to get ready.
		// An enemy nobody has met yet is more urgent than a boss who is still far away.
		const bool bQuickTest = Round->Wave() == 0 && !Round->HasSetup(); // that place is taken in a quick test
		const float NewHigh = bQuickTest ? 0.f : NewEnemy(Q, At.Y + 238 + More), Down = NewHigh > 0.f ? NewHigh + 12.f : 0.f;
		Reaches(280.f, At.Y + 226 + More);
		if (bBossShown && !bQuickTest)
			for (const TPair<FName, int32>& Boss : BossesIn(All)) if (Boss.Value >= Info->Number)
			{
				const int32 Later = Boss.Value - Info->Number;
				const FVector2f Sign2 = At + FVector2f(0, 238 + More + Down);
				if (Down > 0.f && Later > 1) break;
				Reaches(280.f, Sign2.Y + 122);
				Q.Plate(Later ? EPlate::Navy : EPlate::Red, Sign2, { 560, 122 });
				BossLine(Q, Sign2 + FVector2f(22, 20), 512, Boss.Key, Later == 0 ? FString(TEXT("Now!")) : Later == 1 ? FString(TEXT("Next wave")) : FString::Printf(TEXT("Wave %d"), Boss.Value));
				break;
			}
		P.Layer = Q.Layer;
		return;
	}
	const float T = Round->Crowd()->Clock() - Round->News.WaveStarted;
	// The rush at the end of the last wave gets its own sign.
	const FWaveGroup* Rush = Info->Rush();
	const bool bRush = Rush && T >= Rush->StartSecond;
	const float Since = bRush ? T - Rush->StartSecond : T;
	if (Since < 0.f || Since > 3.f || Round->IsOver()) return;
	float Y = 0, Angle = 0;
	if (Since < 2.6f) Drop(Since / .75f, Y, Angle); else Y = -720.f * FMath::Square((Since - 2.6f) / .4f);
	const FPainter B = P.Group({ W * .5f - 490, 186 + Y }, { 980, 330 }, 1.f, Angle, { .5f, -.9f });
	B.Rope(120, 0); B.Rope(842, 0);
	const float Extra = bBoth && !bRush ? 50.f : 0.f;
	Reaches(490.f, 186 + 330 + Extra);
	B.Plate(EPlate::Navy, { 0, 0 }, { 980, 330 + Extra });
	B.Hazard({ 34, 22 }, { 912, 20 }); B.Hazard({ 34, 286 + Extra }, { 912, 20 });
	if (Extra > 0.f) B.Text(Info->Theme, { 490, 220 }, EFont::Sign, FMath::Min(38.f, 38.f * 890.f / FMath::Max(Measure(Info->Theme, Font(EFont::Sign, 38)).X, 1.f)), Mustard, EAlign::Center);
	B.Text(bRush ? TEXT("LAST RUSH!") : FString::Printf(TEXT("WAVE %d"), Info->Number), { 490, 40 }, EFont::Sign, 112, Mustard, EAlign::Center);
	if (bRush) B.Text(TEXT("More ships, all for the tank"), { 490, 168 }, EFont::Sign, 44, Cream, EAlign::Center); else RoadLine(B, { 490, 168 }, 44, 50, 890);
	if (bRush) { const FString Rest = FString::Printf(TEXT("×%d"), Round->HowMany(*Rush, Info->Number)); B.Image(EnemyIcon(Rush->Enemy), { 400, 214 }, { 70, 70 }); B.Text(Rest, { 480, 226 }, EFont::Black, 44); }
	else Chips(B, { 490, 221 + Extra }, 60, 42, 34, true); // clear of the words above
	P.Layer = B.Layer;
}

void SRoundScreens::Help(const FPainter& P) const
{
	const FGameSettings& Set = FGameSettings::Get();
	const FString Steering = Set.KeyOf(EAct::Left,true) == Set.KeyOf(EAct::Right,true) ? Set.Caption(EAct::Left,true) : Set.Caption(EAct::Left,true) + TEXT(" / ") + Set.Caption(EAct::Right,true);
	const FString Gas = FString(Set.Hint(EAct::Go).Key) + TEXT(" ") + Set.Hint(EAct::Brake).Key, Throws = FString(Set.Hint(EAct::Item1).Key) + TEXT(" ") + Set.Hint(EAct::Item2).Key, ThrowsPad = Set.Caption(EAct::Item1,true) + TEXT(" ") + Set.Caption(EAct::Item2,true), GasPad = Set.Caption(EAct::Go,true) + TEXT(" ") + Set.Caption(EAct::Brake,true), Turn = FString(Set.Hint(EAct::Left).Key) + TEXT(" ") + Set.Hint(EAct::Right).Key;
	struct FRow { FKeyName K; const TCHAR* What; };
	TArray<FRow, TInlineAllocator<8>> Rows = {
		{ { *Gas, *GasPad }, TEXT("Gas, brake. Hold in the air to flip") }, { { *Turn, *Steering }, TEXT("Steer") }, { Set.Hint(EAct::Boost), TEXT("Boost") },
		{ Set.Hint(EAct::Drift), TEXT("Brake. With steering: drift") }, { Set.Hint(EAct::Trick), Round->Trick.Exists() ? Round->Trick.Title() : TEXT("The car's trick") }, { { *Throws, *ThrowsPad }, TEXT("Hold: aim. Let go: throw") }, { Set.Hint(EAct::Behind), TEXT("Hold: look behind") }, { Set.Hint(EAct::Reset), TEXT("Back on track") } };
	if (FCalmScreen::IsOn())
	{
		// At the start only what it takes to drive off. H brings all of it.
		if (!bHelpAsked)
		{
			Rows.SetNum(3);
			// Where the others are: H, unless it has another job, and on a gamepad the pause page.
			if (P.bPad) Rows.Add({ Set.Hint(EAct::Menu), TEXT("Pause and see all buttons") });
			else Rows.Add({ Set.Hint(EAct::Help), TEXT("Show all keys") });
		}
		if (const FKeyName Every = FCalmScreen::Key(); *(P.bPad ? Every.Pad : Every.Key)) Rows.Add({ Every, TEXT("Hold: show every sign") });
	}
	if (bHelpAsked || !FCalmScreen::IsOn()) Rows.Add({ Set.Hint(EAct::Build), TEXT("Build or upgrade towers") });
	const FVector2f At(30, 196);
	// The longest key and the longest line decide how wide it gets, also with a gamepad's labels.
	float Keys = 0, Words = 0;
	for (const auto& R : Rows) { Keys = FMath::Max(Keys, (float)FPainter::KeyWidth(R.K, P.bPad)); Words = FMath::Max(Words, (float)Measure(R.What, Font(EFont::Bold, 27)).X); }
	const bool bTeach = FNewcomers::NamesChests() && Round->Arms()->Load.WeaponLevel("SquirtGun") > 0;
	const TCHAR* Jet = TEXT("Squirt gun aims at the nearest surfer");
	if (bTeach) Words = FMath::Max(Words, float(Measure(Jet, Font(EFont::Bold, 27)).X));
	const FVector2f Size(26 + Keys + 22 + Words + 30, 36.f + (Rows.Num() + int32(bTeach)) * 54.f);
	// With all signs it ends above the ones for the trick and for building, and beside the waiting wave. Few signs leave room enough.
	const float Down = H - 26 - 208 - 22 - 78 - (Round->Trick.Exists() ? 86.f : 0.f) - 14.f - At.Y, Along = W * .5f - 280.f - 14.f - At.X;
	const float Sc = FCalmScreen::IsOn() ? 1.f : FMath::Clamp(FMath::Min(Down / Size.Y, Along / Size.X), .5f, 1.f);
	const FPainter Q = P.Group(At, Size, Sc, 0.f, { 0.f, 0.f });
	Q.Plate(EPlate::Navy, { 0, 0 }, Size);
	Covers(At, Size * Sc);
	for (int32 i = 0; i < Rows.Num(); ++i)
	{
		Q.Key(Rows[i].K, FVector2f(26, 24 + i * 54));
		Q.Text(Rows[i].What, FVector2f(48 + Keys, 27 + i * 54), EFont::Bold, 27);
	}
	if (bTeach)
	{
		Q.Image(FLootScreen::Icon("SquirtGun"), { 26, 18.f + Rows.Num() * 54.f }, { 44, 44 });
		Q.Text(Jet, FVector2f(48 + Keys, 27 + Rows.Num() * 54), EFont::Bold, 27);
	}
	P.Layer = Q.Layer;
}

// ================================================================ building

void SRoundScreens::Wallet(const FPainter& P, float X) const
{
	const FString N = Number(FMath::RoundToInt(ShownXp));
	const float Wd = FMath::Max(Measure(N, Font(EFont::Black, 64)).X + 138.f, 280.f);
	const FVector2f At(X + ShakeOf("Wallet"), 26);
	P.Plate(EPlate::Navy, At, { Wd, 114 });
	P.Piece(TEXT("xp-star"), At + FVector2f(18, 17), { 78, 78 });
	P.Text(TEXT("YOUR XP"), At + FVector2f(108, 12), EFont::ExtraBold, 24);
	P.Text(N, At + FVector2f(108, 34), EFont::Black, 64);
}

void SRoundScreens::Shake(FName What) { ShakeWhat = What; ShakeAt = Now; if (Round) Round->Noise2D("Denied"); }
float SRoundScreens::ShakeOf(FName What) const { const float T = Now - ShakeAt; return (What == ShakeWhat || What == "Wallet") && T < .38f ? 12.f * FMath::Sin(T * 42.f) * (1.f - T / .38f) : 0.f; }

FString SRoundScreens::TowerNumber(FName Type) const { return LookOf(Type).Number; }
FString SRoundScreens::MergedPicture(FName Type) const
{
	const FString Pic = TEXT("tower-") + FLootScreen::Icon(Type);
	return HasPicture(Pic) ? Pic : FString();
}
FString SRoundScreens::TowerPicture(FName Type, int32 Path, int32 Tier) const
{
	if (MergedTowers::Info(Type).IsSet()) return MergedPicture(Type);
	const FTowerLook* Found = FindLook(Type);
	const TCHAR* K = Found ? Found->Picture : Type == "Decoy" ? TEXT("decoy") : nullptr;
	if (K)
	{
		const FString Pic = Tier ? FString::Printf(TEXT("%s-%s%d"), K, Path ? TEXT("b") : TEXT("a"), Tier) : FString::Printf(TEXT("%s-0"), K);
		if (HasPicture(Pic)) return Pic;
	}
	const FString Icon = TEXT("tower-") + FLootScreen::Icon(Type);
	return HasPicture(Icon) ? Icon : FString();
}
FString SRoundScreens::TowerPicture(const ATowerActor& T) const
{
	if (MergedTowers::IsMerged(T)) return MergedPicture(T.Info->Name);
	const FIntPoint Look = AEndless::LookOf(Round, T);
	const int32 MainPath = Look.Y > Look.X ? 1 : 0;
	return TowerPicture(T.Info->Name, MainPath, MainPath ? Look.Y : Look.X);
}
FLinearColor SRoundScreens::PathColor(FName Type, int32 Path) const { return Hex(LookOf(Type).Path[Path].Color); }

void SRoundScreens::BuildMap(FPainter& P)
{
	const FKeyName KeyBack = FGameSettings::Get().Hint(EAct::Back);
	const FRoadMap& M = Round->Map();
	HoverRole = INDEX_NONE;
	if (bCompare)
	{
		Forecast.Read(*Round);
		if (!bMouse || bOver) for (int32 K = 0; K < TowerSigns::Count; ++K) if (Spots.Is(TowerSigns::Button(K))) HoverRole = K;
	}
	const auto Flat = [&](const FVector& At) { return FVector2f((At.X - LookAt.X) * .11f + W * .5f, (At.Y - LookAt.Y) * .11f + H * .45f); };
	// The open roads, from ship to tank, and how many surfers are where
	const float Far = FMath::Clamp((Zoom - 26000.f) / FMath::Max(MaxZoom - 26000.f, 1.f), 0.f, 1.f);
	TagBoxes.Reset();
	// Let the sand, snow or tarmac itself show the road. The chevrons run from landing to tank.
	if (bCompare && bLanding) Landing(P, false);
	if (bDirections) for (int32 i = 0; i < FMath::Min(Round->RoadsOpen(), M.Roads.Num()); ++i)
	{
		const FRoad& Road = M.Roads[i];
		FVector2f Last(-1000, -1000);
		for (int32 k = 5; k + 4 < Road.Points.Num(); k += 4)
		{
			const auto Screen = [&](int32 N, FVector2f& O)
			{
				const FVector2f G = Road.Points[N];
				return Project(FVector(G.X, G.Y, Round->Crowd()->RoadGround(i, float(N)) + 40.f), O);
			};
			FVector2f A, B;
			if (!Screen(k, A) || !Screen(k + 4, B) || FVector2f::Distance(A, Last) < 92.f) continue;
			Last = A;
			const FVector2f F = (B - A).GetSafeNormal(), Side(-F.Y, F.X);
			const TArray<FVector2f> Mark{ A - F * 5 + Side * 8, A + F * 4, A - F * 5 - Side * 8 };
			P.Line(Mark, Ink, 8.f); P.Line(Mark, Cream, 4.f);
		}
	}
	LandingHeat(P);
	TMap<FIntPoint, TPair<FVector, int32>> Groups;
	for (const FSurfer& S : Round->Crowd()->Surfers) if (!S.bDead) { auto& G = Groups.FindOrAdd(SquareOf(S)); G.Key += S.Pos; ++G.Value; }
	for (const auto& G : Groups)
	{
		FVector2f O;
		if (!Project(G.Value.Key / G.Value.Value + FVector(0, 0, 300), O)) continue;
		const FString N = FString::FromInt(G.Value.Value);
		const float R = (21.f + FMath::Min(FMath::Sqrt((float)G.Value.Value) * 2.2f, 22.f)) * (1.f - Far * .45f);
		P.Circle(O, R, Red, 4.f);
		P.Text(N, O - FVector2f(0, R * .62f), EFont::Black, R * 1.05f, Cream, EAlign::Center);
	}
	// Under a tower its special square stays in sight: the color around its feet, and the sign beside them.
	for (int32 i = 0; i < M.OwnSites; ++i)
	{
		const int32 Gives = TowerSquares::Of(M.Sites[i]);
		if (Gives == TowerSquares::None || !Round->TowerAt(i)) continue;
		TArray<FVector2f> Q; bool bSeen = true;
		const FTransform T(FRotator(0, M.Sites[i].Yaw, 0), M.Sites[i].Where);
		for (const FVector2D& C : { FVector2D(-560, -560), FVector2D(560, -560), FVector2D(560, 560), FVector2D(-560, 560), FVector2D(-560, -560) }) { FVector2f O; bSeen &= Project(T.TransformPosition(FVector(C, 20)), O); Q.Add(O); }
		if (!bSeen) continue;
		P.Shape(Q, TowerSquares::Color(Gives).CopyWithNewOpacity(.45f)); P.Line(Q, Ink, 7); P.Line(Q, TowerSquares::Color(Gives), 4);
		if (FVector2f Mid; Project(M.Sites[i].Where + FVector(0, 0, 60), Mid)) TowerSquares::Draw(P, Gives, Mid - FVector2f(44.f, 2.f), 15.f);
	}
	for (int32 i = 0; i < M.Sites.Num(); ++i)
	{
		if (Round->TowerAt(i) || M.Sites[i].bAdded || Round->IsCrowded(i)) continue; // a free place without its tower is only ground again
		const FTowerSite& S = M.Sites[i];
		const int32 Gives = TowerSquares::Of(S);
		// Quiet ground is no target for a pointer. Keys and the stick still step over it, because those are good places.
		if (Gives == TowerSquares::None && bMouse && FBuildRules::bAnywhere) continue;
		// The square itself, painted flat on the ground
		TArray<FVector2f> Q; bool bSeen = true;
		const FTransform T(FRotator(0, S.Yaw, 0), S.Where);
		for (const FVector2D& C : { FVector2D(-400, -400), FVector2D(400, -400), FVector2D(400, 400), FVector2D(-400, 400), FVector2D(-400, -400) }) { FVector2f O; bSeen &= Project(T.TransformPosition(FVector(C, 20)), O); Q.Add(O); }
		FVector2f Mid;
		if (!bSeen || !Project(S.Where + FVector(0, 0, 60), Mid)) { Spots.Add({ SpotId(TEXT("Pad"), i), { -900, -900 }, { 1, 1 }, [this, i] { ChooseSite(i); }, false, Flat(S.Where) }); continue; }
		const FName Id = SpotId(TEXT("Pad"), i);
		const bool bOn = (Spots.Is(Id) && !OnGround()) || Pad == i;
		const bool bQuietGround = Gives == TowerSquares::None && FBuildRules::bAnywhere;
		// With a tower in hand, the squares that do something for it stand out and the others step back.
		const bool bSuits = Gives != TowerSquares::None && !Pick.IsNone() && TowerSquares::Helps(Gives, Pick) && Round->Fits(i, Pick);
		FPainter Own = P.Faded(Gives == TowerSquares::None || Pick.IsNone() || bSuits ? 1.f : .3f);
		if (Gives != TowerSquares::None) { Own.Shape(Q, TowerSquares::Color(Gives).CopyWithNewOpacity(.5f)); Own.Line(Q, Ink, 7); Own.Line(Q, TowerSquares::Color(Gives), 4); }
		P.Layer = Own.Layer;
		if (bOn || (!bQuietGround && !bCompare && !Pick.IsNone() && Far < .65f)) { P.Line(Q, bOn ? Ink : Cream, 9); P.Line(Q, bOn ? Mustard : Teal, 5); }
		const float Size = FMath::Clamp(FVector2f::Distance(Q[0], Q[1]) * .55f, 30.f - Far * 12.f, 58.f);
		if (Gives != TowerSquares::None)
		{
			const float R = FMath::Clamp(Size * .5f, 19.f, 30.f) * (bOn ? 1.2f : 1.f);
			if (bSuits) P.Circle(Mid, R + 5.f, Mustard, 2.f, Ink);
			Own.Layer = P.Layer;
			TowerSquares::Draw(Own, Gives, Mid, R);
			P.Layer = FMath::Max(P.Layer, Own.Layer);
			if (bSuits && !bOn)
			{
				// Keep the gain off the car and the words describing the square in focus.
				bool bLeftOf = false;
				for (int32 k = 0; k < M.OwnSites; ++k) if (FVector2f There; k != i && TowerSquares::Of(M.Sites[k]) != TowerSquares::None && Project(M.Sites[k].Where + FVector(0, 0, 60), There)) bLeftOf |= There.X > Mid.X && There.X - Mid.X < 110.f && FMath::Abs(There.Y - Mid.Y) < 34.f;
				const FString Amount = TowerSquares::Short(Gives);
				const float TextWide = Measure(Amount, Font(EFont::Black, 24)).X + 10.f;
				FVector2f CarAt;
				if (Round->Car() && Project(Round->Car()->GetActorLocation(), CarAt) && FMath::Abs(CarAt.Y - Mid.Y) < 45.f &&
					FMath::Abs(CarAt.X - Mid.X) < TextWide + R + 38.f) bLeftOf = CarAt.X > Mid.X;
				if (Mid.X - R - TextWide < 8.f) bLeftOf = false;
				if (Mid.X + R + TextWide > W - 8.f) bLeftOf = true;
				const FVector2f LabelAt = Mid + FVector2f(bLeftOf ? -R - TextWide : R + 10.f, -15.f);
				P.Text(Amount, LabelAt, EFont::Black, 24, Cream, EAlign::Left, 4);
				TagBoxes.Add(FBox2f(LabelAt, LabelAt + FVector2f(TextWide, 32.f)));
			}
		}
		else if (!bCompare && !Chosen.IsValid() && (bOn || (!bQuietGround && (!Pick.IsNone() || Round->AllTowers().IsEmpty())))) { P.Circle(Mid, Size * .5f, Mustard, 4, Ink); P.Fill(Mid - FVector2f(Size * .27f, Size * .07f), { Size * .54f, Size * .14f }, Ink); P.Fill(Mid - FVector2f(Size * .07f, Size * .27f), { Size * .14f, Size * .54f }, Ink); }
		const float Hw = FMath::Max(Size, 60.f - Far * 39.f);
		TagBoxes.Add(FBox2f(Mid - FVector2f(5, 5), Mid + FVector2f(5, 5)));
		Spots.Add({ Id, Mid - FVector2f(Hw, Hw) * .5f, { Hw, Hw }, [this, i] { ChooseSite(i); }, false, Flat(S.Where) });
	}
	// After the squares, so no plus covers the reason
	SpotSays = FSpotSays(); TowerDetail.Reset(); Nearby = INDEX_NONE;
	if (Chosen.IsValid()) QuickPreview();
	if (Chosen.IsValid() && !bGroup) RangeMap(P, *Chosen);
	else if (OnGround() || bHeld) Ground(P);
	else if (!Chosen.IsValid()) Reach(P);
	{
		// What the special square in hand gives, before what is in reach from there.
		const FString On = Spots.Current.ToString();
		const int32 At = OnGround() || bHeld ? Aim.Square : Pad != INDEX_NONE ? Pad : On.StartsWith(TEXT("Pad")) && (!bMouse || bOver) ? FCString::Atoi(*On.Mid(3)) : INDEX_NONE;
		FVector2f Mid;
		if (M.Sites.IsValidIndex(At) && !Round->TowerAt(At) && TowerSquares::Of(M.Sites[At]) != TowerSquares::None && Project(M.Sites[At].Where + FVector(0, 0, 60), Mid))
		{
			const FString Gives = TowerSquares::Says(TowerSquares::Of(M.Sites[At]), Pick);
			const FBuildSpot Spot = Pick.IsNone() ? FBuildSpot() : FBuildRules::Check(*Round, FVector2f(M.Sites[At].Where.X, M.Sites[At].Where.Y), Pick);
			if (!Pick.IsNone() && !Spot.bOk && !Spot.Why.IsEmpty()) SpotSays = { Spot.Why, Mid, false, 0.f };
			else
			{
				const bool Suits = TowerSquares::Helps(TowerSquares::Of(M.Sites[At]), Pick);
				SpotSays = { !Suits || SpotSays.Text.IsEmpty() ? Gives : Gives + TEXT("   /   ") + SpotSays.Text, Mid, Suits && SpotSays.bGood, 0.f };
			}
		}
	}
	Figures(P);
	LinkPairs(P);
	if (bCompare && bLanding) Landing(P, true);
	CarrierTags(P, &TagBoxes);
	CarMarker(P, FBox2f(FVector2f(0, 145), FVector2f(RackWidth(), MapBottom())));
	SquareGain(P);
	if (!CardAlone()) SaySpot(P);
	if (bCompare) { LandingCard(P); MergeSign(P); Overview(P); ZoomSigns(P); PlaceSigns(P); return; }
	Wallet(P, 30);
	const bool bPlacing = !Pick.IsNone() || Pad != INDEX_NONE || bHeld;
	if (!bPlacing && !Chosen.IsValid() && Now - SoldAt < 2.2)
	{
		P.Plate(EPlate::Teal, { W * .5f - 320.f, 24.f }, { 640, 76 });
		const float Px = 28.f * FMath::Min(1.f, 575.f / FMath::Max(1.f, Measure(Goodbye, Font(EFont::Black, 28)).X));
		P.Text(Goodbye, { W * .5f, 42.f }, EFont::Black, Px, Cream, EAlign::Center);
	}
	else if (!bPlacing && !Chosen.IsValid())
	{
		P.Plate(EPlate::Navy, { W * .5f - 200, -20 }, { 400, 134 });
		P.Text(TEXT("TIME OUT!"), { W * .5f, 8 }, EFont::Sign, 42, Mustard, EAlign::Center);
		const int32 N = Round->SurfersLeft();
		P.Text(N ? FString::Printf(TEXT("%d surfer%s waiting politely"), N, N == 1 ? TEXT(" is") : TEXT("s are")) : TEXT("Nobody around. Take your time"), { W * .5f, 62 }, EFont::Bold, 26, Cream, EAlign::Center);
	}
	const FKeyName Out = FGameSettings::Get().HintOnPage(EAct::Build, KeyBack);
	const float LW = Measure(TEXT("Back to driving"), Font(EFont::Sign, 28)).X, KW = FPainter::KeyWidth(Out, P.bPad), BW = LW + KW + 62;
	const FVector2f Exit(W - 30 - BW, 28);
	if (Spots.Is("Leave")) P.FocusRing(Exit, { BW, 72 });
	P.Plate(EPlate::Cream, Exit, { BW, 72 }); P.Key(Out, Exit + FVector2f(20, 14)); P.Text(TEXT("Back to driving"), Exit + FVector2f(36 + KW, 16), EFont::Sign, 28, Ink);
	Spots.Add({ "Leave", Exit, { BW, 72 }, [this] { Round->SetBuilding(false); } });
	if (bPlacing)
	{
		const bool bAny = FBuildRules::bAnywhere && FBuildRules::Knows(*Round);
		const FTowerInfo* I = Pick.IsNone() ? nullptr : FGameData::Get().Tower(Pick);
		const FString S = I ? FString::Printf(TEXT("%s to build your %s"), bAny ? P.bPad ? TEXT("Pick any place") : TEXT("Click any place") : P.bPad ? TEXT("Pick a square") : TEXT("Click a square"), *I->DisplayName.ToLower()) : bHeld ? TEXT("What goes here?") : TEXT("What goes on this square?");
		const float SW = Measure(S, Font(EFont::Bold, 30)).X + 56;
		P.Plate(EPlate::Cream, { W * .5f - SW * .5f, 32 }, { SW, 64 }); P.Text(S, { W * .5f, 44 }, EFont::Bold, 30, Ink, EAlign::Center);
	}
	// The cards say how high they stand, so the line above them never sits on a tower's head.
	const float CardsTop = Cards(P);
	if (Chosen.IsValid()) { QuickBoard(P); return; }
	if (bDetailsBelow && !TowerDetail.IsEmpty())
	{
		const float Width = FMath::Min(W - 40.f, Measure(TowerDetail, Font(EFont::Bold, 27)).X * 1.09f + 60.f);
		const FVector2f Bar((W - Width) * .5f, CardsTop - 62.f);
		P.Plate(EPlate::Navy, Bar, { Width, 54 });
		P.Text(TowerDetail, Bar + FVector2f(30, 10), EFont::Bold, 27);
		return;
	}
	const FKeyName ChooseKey = FGameSettings::Get().Hint(EAct::Accept);
	FString Guide = P.bPad ? (FBuildRules::bAnywhere ? TEXT("Choose     Right stick: aim     Left stick: good places     Triggers: zoom") : TEXT("Choose     Right stick: move     Triggers: zoom"))
		: TEXT("Choose     Drag a card to build     Hold a tray key to repeat     Wheel: zoom");
	if (P.bPad && !Pick.IsNone() && bRepeat)
	{
		const FGameSettings& Buttons = FGameSettings::Get();
		Guide = bPinned ? TEXT("Build again     ") + Buttons.Caption(EAct::Goal,true) + TEXT(" to stop     ") + Buttons.Caption(EAct::Back,true) + TEXT(" to cancel")
			: TEXT("Build     ") + Buttons.Caption(EAct::Goal,true) + TEXT(" to keep placing     Right stick to aim");
	}
	else if (P.bPad && Round->TowerKinds().Num() > 1) Guide += TEXT("     ") + FGameSettings::Get().Caption(EAct::Path1,true) + TEXT(" / ") + FGameSettings::Get().Caption(EAct::Path2,true) + TEXT(" for tower");
	if (bShortCards && Spots.Current.ToString().StartsWith(TEXT("Card")) && (!bMouse || bOver))
	{
		const FName Card(*Spots.Current.ToString().Mid(4));
		Guide = LookOf(Card).Role;
		if (bQuick && bGroupGoals) Guide += P.bPad ? TEXT("     ") + FGameSettings::Get().Caption(EAct::Goal,true) + TEXT(" for group goal") : FString(TEXT("     Right-click for group goal"));
		if (const FTowerInfo* Info = FGameData::Get().Tower(Card); Info && Info->BuildXp > FClam::Purse(*Round))
			Guide += FString::Printf(TEXT("     Need %d more XP"), Info->BuildXp - FClam::Purse(*Round));
	}
	const float KeyRoom = FPainter::KeyWidth(ChooseKey, P.bPad) + 12.f;
	const FVector2f GuideAt((W - KeyRoom - Measure(Guide, Font(EFont::Bold, 25)).X) * .5f, bShortCards ? CardsTop - 55.f : FMath::Min(H - 306.f, CardsTop - 50.f));
	P.Key(ChooseKey, GuideAt);
	P.Text(Guide, GuideAt + FVector2f(KeyRoom, 5), EFont::Bold, 25, Cream, EAlign::Left, 4);
}

void SRoundScreens::PickTower(ATowerActor& T)
{
	if (UProfile* Me = UProfile::Get(Round)) Me->LearnedBuild(UProfile::EBuildLesson::Select);
	Selected.Reset(); CompareArea = FBox2f(ForceInit);
	Chosen = &T; GoalNoticeAt = -100.; SaleTarget.Reset();
	bGroup = bAllTiers = bReturnQuick = bPinned = bCentre = bRepeated = bPhoneAll = false;
	PhoneFor.Reset();
	if (Fingers::Has()) FGameSettings::Get().Set("autoseen", 1, Round->GetWorld()); // the card itself says the rest
	FrameTower(T);
	ATowerActor* Mate = nullptr; FMergeInfo Becomes;
	const bool bMerge = !T.IsKnockedOut() && MergedTowers::Offered(*Round, T, Mate, Becomes);
	if (bMerge || MergedTowers::Whole(*Round, T)) { SubPath = T.Tier[0] >= 6 ? 0 : 1; SubTier = 6; }
	else if (const int32 Planned = T.GoalPath(); Planned != INDEX_NONE) { SubPath = Planned; SubTier = T.Goals[Planned]; }
	else { const int32 Main = T.Tier[1] > T.Tier[0] ? 1 : 0; SubPath = NextTier(T, Main) ? Main : 1 - Main; SubTier = FMath::Max(NextTier(T, SubPath), 1); }
	Pick = NAME_None; Pad = INDEX_NONE; bHeld = false;
	FVector2f S; bLeftSide = !Project(T.GetActorLocation(), S) || S.X > W * .5f;
	Spots.Focus(T.IsBroken() ? FName("Fix") : bMerge ? FName("Merge") : SpotId(TEXT("Tier"), SubPath * 10 + SubTier));
}

void SRoundScreens::CarMarker(const FPainter& P, const FBox2f& Room)
{
	if (CarScale <= 0.f) return;
	const FVector Car = Round->Car()->GetActorLocation();
	const float K = CarScale * .01f;
	const FVector2f Mid = Room.GetCenter(), Half = Room.GetSize() * .5f - FVector2f(44, 51) * K;
	FVector2f Point;
	if (!Project(Car, Point)) Point = Mid + FVector2f(Car.X - LookAt.X, Car.Y - LookAt.Y);
	const FVector2f D = Point - Mid;
	const float Factor = FMath::Max(1.f, FMath::Max(FMath::Abs(D.X) / FMath::Max(1.f, Half.X), FMath::Abs(D.Y) / FMath::Max(1.f, Half.Y)));
	const FVector2f At = Mid + D / Factor;
	if (!FullBoard()) TagBoxes.Add(FBox2f(At - FVector2f(34, 50) * K, At + FVector2f(34, 50) * K));
	const float Angle = FMath::DegreesToRadians(Round->Car()->GetActorRotation().Yaw);
	const FVector2f F(FMath::Cos(Angle), FMath::Sin(Angle)), Side(-F.Y, F.X);
	const FLinearColor Mint = Hex(0x53FFCE);
	P.Circle(At, 23.f * K, Ink, 3.f * K, Mint);
	P.Shape(TArray<FVector2f>{ At + F * (18.f * K), At + (Side * 13.f - F * 12.f) * K, At - F * (6.f * K), At - (Side * 13.f + F * 12.f) * K }, Mint);
	if (Factor > 1.f)
	{
		const FVector2f Out = D.GetSafeNormal(), Across(-Out.Y, Out.X);
		P.Shape(TArray<FVector2f>{ At + Out * (41.f * K), At + (Out * 26.f + Across * 10.f) * K, At + (Out * 26.f - Across * 10.f) * K }, Mint);
	}
	const float Offset = Factor > 1.f && D.Y > 0.f ? -49.f : 22.f;
	if (!bCompare) P.Text(TEXT("YOU"), At + FVector2f(0, Offset * K), EFont::Black, 21.f * K, Mint, EAlign::Center, 4);
}

void SRoundScreens::Reach(const FPainter& P) const
{
	if (!bReachShown) return;
	const FString On = Spots.Current.ToString();
	const FRoadMap& M = Round->Map();
	const int32 Site = Pad != INDEX_NONE ? Pad : On.StartsWith(TEXT("Pad")) ? FCString::Atoi(*On.Mid(3)) : INDEX_NONE;
	if (!M.Sites.IsValidIndex(Site) || Round->TowerAt(Site)) return;
	// The tower in hand, or the one you are looking at in the list. Without either, the first in the list.
	const FName Kind = !Pick.IsNone() ? Pick : On.StartsWith(TEXT("Card")) ? FName(*On.Mid(4)) : Round->TowerKinds().Num() ? Round->TowerKinds()[0] : NAME_None;
	Reach(P, M.Sites[Site].Where, Kind, true);
}

void SRoundScreens::Reach(const FPainter& P, const FVector& Where, FName Kind, bool bAllowed) const
{
	const FRoadMap& M = Round->Map();
	const auto Label = [&](const FString& S, bool bGood)
	{
		FVector2f Mid;
		if (!bAllowed || !Project(Where + FVector(0, 0, 60), Mid)) return;
		SpotSays = { S, Mid, bGood, 0.f };
	};
	// He reaches towers, not roads.
	if (bCompare && Pick.IsNone() && !bHeld) return;
	if (const FString S = FMax::Promise(*Round, Where, Kind); !S.IsEmpty()) { Label(S, FMax::Worth(*Round, Where, Kind) > 0.f); return; }
	const FDataRow* Row = FGameData::Get().Table("tower_stats").Find(FName(*(Kind.ToString() + TEXT("_Base_0_Range"))));
	if (!Row) return;
	const bool bLookout = M.Sites.ContainsByPredicate([&Where](const FTowerSite& S) { return TowerSquares::Of(S) == TowerSigns::Far && S.Where.Equals(Where, 1.); });
	const float Far = Row->Num("Value") * 100.f * (bLookout ? 1.f + TowerSquares::Amount(TowerSigns::Far) : 1.f);
	const FVector2f Here(Where.X, Where.Y);
	int32 Metres = 0, Later = 0;
	const float Pulse = .8f + .2f * Beat(Now * 5.0);
	// How many of a hundred come past, and the ground all of it is about
	const TArray<ACrowd::FTrail>& People = Round->Crowd()->Trails(bCompare ? Forecast.Wave : 0);
	int32 Seen = 0, Free = 0;
	for (const ACrowd::FTrail& T : People)
	{
		Free += T.bFree;
		Seen += T.Points.ContainsByPredicate([&](const FVector& At) { return FVector2f::Distance(FVector2f(At.X, At.Y), Here) <= Far; });
	}
	{
		TArray<FVector2f> Rim; bool bAll = true;
		for (int32 k = 0; k <= 72; ++k)
		{
			const FVector2f D = FVector2f(FMath::Cos(k * PI / 36.f), FMath::Sin(k * PI / 36.f)) * Far;
			FVector2f O; bAll &= Project(Where + FVector(D.X, D.Y, 45.), O); Rim.Add(O);
		}
		if (bAll) { P.Shape(Rim, Mustard.CopyWithNewOpacity(.16f)); P.Line(Rim, Ink.CopyWithNewOpacity(.5f), 9.f); P.Line(Rim, Mustard.CopyWithNewOpacity(.9f * Pulse), 5.f); }
	}
	for (int32 i = 0; i < M.Roads.Num(); ++i)
	{
		// Roads that open later are there too, but pale: a tower stands for the whole round.
		const bool bOpen = i < Round->RoadsOpen();
		TArray<FVector2f> L;
		const auto Flush = [&] { if (L.Num() > 1) { P.Line(L, Ink.CopyWithNewOpacity(bOpen ? .55f : .3f), bOpen ? 30.f : 22.f); P.Line(L, (bOpen ? Mustard : Cream).CopyWithNewOpacity(bOpen ? .9f * Pulse : .5f), bOpen ? 21.f : 14.f); if (bOpen) P.Line(L, Cream.CopyWithNewOpacity(.9f), 7.f); } L.Reset(); };
		const TArray<FVector2f>& Points = M.Roads[i].Points;
		for (int32 k = 0; k < Points.Num(); ++k)
		{
			if (FVector2f::Distance(Points[k], Here) > Far) { Flush(); continue; }
			++(bOpen ? Metres : Later);
			FVector2f O;
			if (L.Num() && k % 3) continue;
			if (Project(FVector(Points[k].X, Points[k].Y, Round->Crowd()->RoadGround(i, float(k)) + 45.f), O)) L.Add(O); else Flush();
		}
		Flush();
	}
	const FTowerInfo* I = FGameData::Get().Tower(Kind);
	if (!I) return;
	const FString S = Free ? FString::Printf(TEXT("%s sees %d of %d surfers"), *I->DisplayName, Seen, People.Num()) : Metres && Later ? FString::Printf(TEXT("%s: %d m of road, %d m later"), *I->DisplayName, Metres, Later) : Metres ? FString::Printf(TEXT("%s: %d m of road"), *I->DisplayName, Metres)
		: Later ? FString::Printf(TEXT("%s: no road yet, %d m later"), *I->DisplayName, Later) : FString::Printf(TEXT("%s reaches no road from here"), *I->DisplayName);
	if (bCompare && bRoadCrowds && bAllowed && People.Num() == 100 && Project(Where, NearPoint))
	{
		NearKind = Kind; Nearby = Seen;
	}
	else Label(S, (Free ? Seen : Metres + Later) > 0);
}

float SRoundScreens::Cards(FPainter& All)
{
	const float Width = RackWidth();
	const TArray<FName>& Types = Round->TowerKinds();
	const int32 N = Types.Num();
	// Up to five kinds get the big card with its sentence. More get a slim one: picture, price and name, and the sentence moves to a sign above the card you're on.
	// Endless brings every kind you own, so past ten there are two rows.
	const bool bSlim = N > 5;
	const int32 Rows = N > 10 ? 2 : 1, Across = FMath::Max(FMath::DivideAndRoundUp(N, Rows), 1);
	const FVector2f Size = bShortCards ? FVector2f(298, 116) : bSlim ? FVector2f(222, 180) : FVector2f(400, 206);
	const float Gap = bSlim ? 14.f : 22.f, Pitch = Size.X + Gap, Head = bShortCards ? 8.f : bSlim ? 30.f : 20.f;
	const float Fit = FMath::Min(Rows > 1 ? .86f : 1.f, (Width - 40.f) / FMath::Max(Across * Pitch - Gap, 1.f));
	const float Top = H - 28 - Size.Y * Fit - (Rows - 1) * (Size.Y + Head + 8) * Fit;
	FVector2f SignAt = FVector2f::ZeroVector; FString Sign1; bool bSignOn = false;
	for (int32 i = 0; i < N; ++i)
	{
		const FName Type = Types[i];
		const FTowerInfo* I = FGameData::Get().Tower(Type);
		if (!I) continue;
		const bool bPoor = FClam::Purse(*Round) < I->BuildXp;
		const FName Id(*(TEXT("Card") + Type.ToString()));
		const int32 RowAt = i / Across, InLine = FMath::Min(Across, N - RowAt * Across);
		const float X = Width * .5f - (InLine * Pitch - Gap) * Fit * .5f + (i % Across) * Pitch * Fit;
		const FVector2f Place(X + ShakeOf(Id), Top + RowAt * (Size.Y + Head + 8) * Fit), At(0, 0);
		FPainter P = All.Group(Place, Size, Fit, 0.f, { 0, 0 });
		if (Spots.Is(Id)) P.FocusRing(At, Size);
		P.Plate(bPoor ? EPlate::Off : Pick == Type ? EPlate::Mustard : EPlate::Navy, At, Size);
		const FLinearColor Text = Pick == Type && !bPoor ? Ink : Cream, Tint = bPoor ? FLinearColor(.55f, .55f, .55f) : FLinearColor::White;
		// The number key that takes this card. Ten keys, so the eleventh card has none.
		const FString Digit = i < 10 && !All.bPad ? FString::FromInt((i + 1) % 10) : FString();
		if (bShortCards)
		{
			P.Standing(TowerPicture(Type, 0, 0), { 6, -7 }, { 88, 114 }, Tint);
			const float Px = FMath::Min(28.f, 28.f * 184.f / FMath::Max(Measure(I->DisplayName, Font(EFont::Sign, 28)).X, 1.f));
			P.Text(I->DisplayName, { 98, 15 }, EFont::Sign, Px, Text);
			P.Piece(TEXT("xp-star"), { 98, 60 }, { 38, 38 });
			P.Text(FString::FromInt(I->BuildXp), { 140, 56 }, EFont::Black, 34, bPoor ? Mustard : Text);
			if (!Digit.IsEmpty()) { P.Fill({ 246, 61 }, { 32, 36 }, Ink, 6); P.Text(Digit, { 262, 63 }, EFont::Black, 24, Cream, EAlign::Center); }
			if (FFlyerFacts::bSymbol && FFlyerFacts::Always(Type)) FFlyerFacts::Kite(P, { 22, 84 }, 23);
		}
		else if (bSlim)
		{
			P.Standing(TowerPicture(Type, 0, 0), At + FVector2f(6, -Head), { 104, 136 + Head }, Tint);
			const float PW = P.Text(FString::FromInt(I->BuildXp), At + FVector2f(208, 28), EFont::Black, 40, Text, EAlign::Right);
			P.Piece(TEXT("xp-star"), At + FVector2f(208 - PW - 46, 33), { 40, 40 });
			if (bPoor) P.Text(FString::Printf(TEXT("%d more"), I->BuildXp - FClam::Purse(*Round)), At + FVector2f(208, 84), EFont::ExtraBold, 22, Mustard, EAlign::Right);
			P.Text(I->DisplayName, At + FVector2f(111, 139), EFont::Sign, FMath::Min(25.f, 25.f * 200.f / FMath::Max(Measure(I->DisplayName, Font(EFont::Sign, 25)).X, 1.f)), Text, EAlign::Center);
			if (!Digit.IsEmpty()) { P.Fill(At + FVector2f(186, 104), { 28, 30 }, Ink.CopyWithNewOpacity(.55f), 7); P.Text(Digit, At + FVector2f(200, 105), EFont::ExtraBold, 21, Cream, EAlign::Center); }
			if (Spots.Is(Id) || (Pick == Type && !bSignOn)) { bSignOn = true; Sign1 = LookOf(Type).Role; SignAt = FVector2f(Place.X + Size.X * Fit * .5f, 0); }
			if (FFlyerFacts::bSymbol && FFlyerFacts::Always(Type)) FFlyerFacts::Kite(P, At + FVector2f(24, 104), 24); // hits flyers, see FlyerFacts.h
		}
		else
		{
			P.Standing(TowerPicture(Type, 0, 0), At + FVector2f(16, -20), { 138, 214 }, Tint);
			P.Text(I->DisplayName, At + FVector2f(158, 14), EFont::Sign, FMath::Min(29.f, 29.f * 218.f / FMath::Max(Measure(I->DisplayName, Font(EFont::Sign, 29)).X, 1.f)), Text);
			P.Wrapped(LookOf(Type).Role, At + FVector2f(158, 56), 222, EFont::Bold, 25, Text, 1.12f);
			if (bPoor) P.Text(FString::Printf(TEXT("%d more"), I->BuildXp - FClam::Purse(*Round)), At + FVector2f(158, 154), EFont::ExtraBold, 25, Mustard);
			const float PW = P.Text(FString::FromInt(I->BuildXp), At + FVector2f(380, 142), EFont::Black, 42, Text, EAlign::Right);
			P.Piece(TEXT("xp-star"), At + FVector2f(380 - PW - 50, 146), { 44, 44 });
			if (!Digit.IsEmpty() && N > 4) { P.Fill(At + FVector2f(362, 10), { 28, 30 }, Ink.CopyWithNewOpacity(.55f), 7); P.Text(Digit, At + FVector2f(376, 11), EFont::ExtraBold, 21, Cream, EAlign::Center); }
			if (FFlyerFacts::bSymbol && FFlyerFacts::Always(Type)) FFlyerFacts::Kite(P, At + FVector2f(34, 156), 30); // hits flyers, see FlyerFacts.h
		}
		All.Layer = P.Layer;
		// For the keys, the cards are a block of their own far below everything on the map.
		FSpot Card{ Id, Place, Size * Fit, [this, Type] { ChooseCard(Type); }, false, FVector2f(Place.X + Size.X * Fit * .5f, H + 4000.f + RowAt * 300.f) };
		if (bShortCards) { Card.DuckAt = FVector2f(4, 64) * Fit; Card.DuckSize = .58f * Fit; }
		else if (bSlim) { Card.DuckAt = FVector2f(124, 102) * Fit; Card.DuckSize = .52f * Fit; } // inside the card, off the sign above it and the names in the row above
		Spots.Add(MoveTemp(Card));
	}
	if (bShortCards) return Top - Head;
	float Above = Top - (bSlim ? Head * Fit : 72.f); // a big card has the duck on top
	if (bSignOn)
	{
		// What the tower does, for the card you're on. Slim cards have no room for it.
		const float SW = Measure(Sign1, Font(EFont::Bold, 25)).X + 48;
		Above -= 62;
		const FVector2f At(FMath::Clamp(SignAt.X - SW * .5f, 20.f, Width - 20.f - SW), Above);
		All.Plate(EPlate::Navy, At, { SW, 54 });
		All.Text(Sign1, At + FVector2f(24, 10), EFont::Bold, 25, Cream);
	}
	else if (bSlim) Above -= 62; // so the line above doesn't jump when the sign comes
	return Above;
}

void SRoundScreens::StepCard(int32 Way)
{
	const TArray<FName>& Types = Round->TowerKinds();
	if (Types.IsEmpty() || Chosen.IsValid()) return;
	const FString On = Spots.Current.ToString();
	int32 At = !Pick.IsNone() ? Types.Find(Pick) : On.StartsWith(TEXT("Card")) ? Types.Find(FName(*On.Mid(4))) : INDEX_NONE;
	if (At == INDEX_NONE) At = Way > 0 ? -1 : 0;
	// On to the next one you can pay for. If there is none, the neighbour shakes its head.
	for (int32 Tries = 0; Tries < Types.Num(); ++Tries)
	{
		At = (At + Way + Types.Num()) % Types.Num();
		const FTowerInfo* I = FGameData::Get().Tower(Types[At]);
		if (I && FClam::Purse(*Round) >= I->BuildXp) { GrabCard(At); return; }
	}
	GrabCard((At + Way + Types.Num()) % Types.Num());
}

void SRoundScreens::GrabCard(int32 Which)
{
	const TArray<FName>& Types = Round->TowerKinds();
	if (!Types.IsValidIndex(Which) || FullBoard()) return;
	const FName Type = Types[Which];
	Spots.Focus(FName(*(TEXT("Card") + Type.ToString())));
	// With a place already waiting, the card builds there, exactly like a click on it. Otherwise it's the tower in your hand now.
	if (bHeld || Pad != INDEX_NONE || Pick != Type) ChooseCard(Type);
}

bool SRoundScreens::OnGround() const
{
	return !Chosen.IsValid() && FBuildRules::bAnywhere && IsMapOpen() && !bHeld && Pad == INDEX_NONE && (bPlaced && Fingers::Used() && !Pick.IsNone() ? true : bMouse ? !bOver : bCentre) && FBuildRules::Knows(*Round);
}

bool SRoundScreens::PointedAt(FVector2f& Out) const
{
	if (bPlaced && Fingers::Used() && !Pick.IsNone()) { Out = PlaceAt; return true; }
	// Without a mouse it's the middle of the view, which is what the camera looks at.
	if (!bMouse) { Out = FVector2f(LookAt.X, LookAt.Y); return true; }
	FVector From, Way;
	if (!Owner.IsValid() || !Owner->DeprojectScreenPositionToWorld(MousePx.X, MousePx.Y, From, Way)) return false;
	FHitResult Hit;
	if (Round->GetWorld()->LineTraceSingleByObjectType(Hit, From, From + Way * FMath::Max(150000., MaxZoom * 2.0), FCollisionObjectQueryParams(ECC_WorldStatic), FCollisionQueryParams(SCENE_QUERY_STAT(BuildPointer), false))) { Out = FVector2f(Hit.ImpactPoint.X, Hit.ImpactPoint.Y); return true; }
	return false;
}

bool SRoundScreens::Placing() const { return Fingers::Used() && !Pick.IsNone() && !Chosen.IsValid() && IsMapOpen() && !Selling() && FBuildRules::bAnywhere && FBuildRules::Knows(*Round); }

void SRoundScreens::PlaceFinger(FVector2f Pixels)
{
	// 18 mm above the finger, so nothing hides it.
	const float Unit = Owner->ViewScale();
	PlacePoint({ Pixels.X, FMath::Max(Pixels.Y - 266.f * Unit, 8.f * Unit) });
}

void SRoundScreens::NudgePlace(FVector2f By) { PlacePoint(PlacePx + By); }

void SRoundScreens::PlacePoint(FVector2f Spot)
{
	PlacePx = Spot;
	bMouse = true; bOver = false; MousePx = Spot; bPlaced = false;
	FVector2f At;
	const bool bGround = PointedAt(At);
	bPlaced = true;
	if (!bGround) return;
	const int32 Was = PlaceOn;
	PlaceAt = At; PlaceOn = INDEX_NONE;
	// The marked squares pull from farther away than the other good places.
	float Best = 1.f;
	const FVector2f Sheet = ToSheet(Spot);
	for (int32 i = 0; i < Round->Map().OwnSites; ++i)
	{
		FVector2f Mid;
		if (Round->TowerAt(i) || Round->IsCrowded(i) || !Project(Round->Map().Sites[i].Where, Mid)) continue;
		const float Far = FVector2f::Distance(Sheet, Mid) / (TowerSquares::IsQuiet(Round->Map().Sites[i]) ? 30.f : 54.f);
		if (Far < Best) { Best = Far; PlaceOn = i; PlaceAt = FVector2f(Round->Map().Sites[i].Where.X, Round->Map().Sites[i].Where.Y); }
	}
	if (PlaceOn != INDEX_NONE && PlaceOn != Was) Fingers::Tick();
}

void SRoundScreens::KeepPlace(bool bBack)
{
	if (bBack) { PlaceAt = PlaceWas; PlaceOn = INDEX_NONE; return; }
	PlaceWas = PlaceAt;
	// A drag starts from where it stands on the screen right now.
	FVector2f Is;
	if (Project(FVector(PlaceAt.X, PlaceAt.Y, Round->Crowd()->Grid.HeightAt(PlaceAt)), Is)) PlacePx = (Is * HudScale + FVector2f(SheetX, 0.f)) * Owner->ViewScale();
}

bool SRoundScreens::OnSign(FVector2f Pixels) const
{
	const FName Was = Spots.Current;
	const bool bHit = Spots.Hover(ToSheet(Pixels));
	const FString On = Spots.Current.ToString();
	Spots.Focus(Was);
	return bHit && !On.StartsWith(TEXT("Pad")) && !On.StartsWith(TEXT("Tower"));
}

void SRoundScreens::LetCardStand(FVector2f Pixels)
{
	bDraggingCard = false;
	if (ToSheet(Pixels).Y > MapBottom()) { Pick = NAME_None; bPlaced = false; }
}

void SRoundScreens::CancelDrag()
{
	if (!bDraggingCard) return;
	bDraggingCard = false;
	if (!bPlaced) Pick = NAME_None;
}

void SRoundScreens::ConfirmPlace()
{
	if (!Placing() || !bPlaced) return;
	HeldAt = PlaceAt;
	if (!FBuildRules::Check(*Round, HeldAt, Pick).bOk) { Shake("Ground"); return; }
	if (!BuildHere(Pick)) { Shake(FName(*(TEXT("Card") + Pick.ToString()))); return; }
	bPlaced = false;
	Fingers::Buzz(Fingers::EBuzz::Bump);
}

void SRoundScreens::ZoomSigns(FPainter& P)
{
	if (!Fingers::Used() || CardAlone() || bPhoneAll || Selling()) return;
	constexpr float R = 50.f;
	const bool bRight = FGameSettings::Get().Num("tleft") != 0; // on the other side of the tick
	for (const int32 Way : { -1, 1 })
	{
		const FVector2f C(bRight ? W - R - 12.f : R + 12.f, MapBottom() - R - 8.f - (Way > 0 ? 2.f * R + 24.f : 0.f));
		const bool bMay = Way > 0 ? Zoom > 7001.f : !bOverview;
		const FPainter Q = P.Faded(bMay ? 1.f : .4f);
		Q.Circle(C, R, Navy, 6.f, Ink);
		Q.Fill(C - FVector2f(25, 6), { 50, 12 }, Cream, 4);
		if (Way > 0) Q.Fill(C - FVector2f(6, 25), { 12, 50 }, Cream, 4);
		P.Layer = Q.Layer;
		Spots.Add({ Way > 0 ? FName("ZoomIn") : FName("ZoomOut"), C - FVector2f(R, R), FVector2f(R, R) * 2.f, [this, Way]
		{
			// Towards the middle of the picture, and not towards the button.
			MousePx = FVector2f((W * .5f * HudScale + SheetX) * Owner->ViewScale(), MapBottom() * .55f * HudScale * Owner->ViewScale());
			ZoomBy(Way > 0 ? .72f : 1.39f);
			Fingers::Tick();
		}, true });
	}
}

/** The cross and the tick stay under the thumb that holds the phone, wherever the tower is. Beside the tower they were mostly in the middle, where neither thumb gets without letting go. */
void SRoundScreens::PlaceSigns(FPainter& P)
{
	if (!Placing() || !bPlaced) return;
	constexpr float R = 62.f;
	const bool bLeft = FGameSettings::Get().Num("tleft") != 0;
	for (const int32 Way : { -1, 1 })
	{
		const FVector2f C(bLeft ? R + 12.f : W - R - 12.f, MapBottom() - R - 8.f - (Way < 0 ? 2.f * R + 26.f : 0.f));
		const FName Id = Way > 0 ? FName("PlaceYes") : FName("PlaceNo");
		const FPainter Q = P.Faded(Way > 0 && !Aim.bOk ? .4f : 1.f);
		Q.Circle(C, R, Way > 0 ? Green : Red, 7.f, Ink);
		Q.Piece(Way > 0 ? TEXT("check") : TEXT("cross"), C - FVector2f(34, 34), { 68, 68 });
		P.Layer = Q.Layer;
		Spots.Add({ Id, C - FVector2f(R, R), FVector2f(R, R) * 2.f, [this, Way] { if (Way > 0) ConfirmPlace(); else { Pick = NAME_None; bPlaced = false; } }, true });
	}
}

void SRoundScreens::ChooseGround()
{
	FVector2f At;
	if (!PointedAt(At)) return;
	const FName Type = !Pick.IsNone() ? Pick : Round->TowerKinds().Num() ? Round->TowerKinds()[0] : NAME_None;
	Aim = FBuildRules::Check(*Round, At, Type);
	if (!Aim.bOk) { Shake("Ground"); return; }
	HeldAt = At;
	if (Pick.IsNone()) { bHeld = true; Spots.Focus(FName(*(TEXT("Card") + Type.ToString()))); Round->Noise2D("Click"); return; }
	if (!BuildHere(Pick)) Shake(FName(*(TEXT("Card") + Pick.ToString())));
}

bool SRoundScreens::BuildHere(FName Type)
{
	const FBuildSpot Spot = FBuildRules::Check(*Round, HeldAt, Type);
	ATowerActor* T = Spot.bOk ? Round->BuildAt(Spot, Type) : nullptr;
	if (!T) return false;
	AfterBuild(T);
	if (bOverview) MeasureMap();
	return true;
}

/** Everything about a place away from the squares: its outline in green or red, why not, the reach, and a tower it could merge with. */
void SRoundScreens::Ground(const FPainter& P)
{
	// A pointer over the sky has no world position. Never mark the map origin instead.
	if (bCompare && Pick.IsNone() && !bHeld) return;
	if (!Aim.bOk && Aim.Why.IsEmpty()) return;
	const FString On = Spots.Current.ToString();
	const FName Kind = !Pick.IsNone() ? Pick : bHeld && On.StartsWith(TEXT("Card")) ? FName(*On.Mid(4)) : NAME_None;
	const FLinearColor C = Aim.bOk ? Hex(0x7ED957) : Red;
	if (!Kind.IsNone()) Reach(P, Aim.Where, Kind, Aim.bOk);
	TArray<FVector2f> Q; bool bSeen = true;
	const FTransform T(FRotator(0, Aim.Yaw, 0), Aim.Where);
	for (const FVector2D& Corner : { FVector2D(-400, -400), FVector2D(400, -400), FVector2D(400, 400), FVector2D(-400, 400), FVector2D(-400, -400) }) { FVector2f O; bSeen &= Project(T.TransformPosition(FVector(Corner, 20)), O); Q.Add(O); }
	FVector2f Mid;
	if (!bSeen || !Project(Aim.Where + FVector(0, 0, 60), Mid)) return;
	P.Shape(Q, C.CopyWithNewOpacity(.28f)); P.Line(Q, Ink, 9); P.Line(Q, C, 5);
	if (Round->AllTowers().IsValidIndex(Aim.Partner))
	{
		FVector2f Other;
		if (Project(Round->AllTowers()[Aim.Partner]->GetActorLocation() + FVector(0, 0, 60), Other)) { const TArray<FVector2f> L = { Mid, Other }; P.Line(L, Ink, 13); P.Line(L, Mustard, 7); }
	}
	// With a gamepad or keys nothing else says where the middle is.
	if (!bMouse && !bHeld) { P.Circle(Mid, 17, Ink); P.Circle(Mid, 13, C, 3, Cream); }
	if (Aim.bOk) return;
	SpotSays = { Aim.Why, Mid, false, ShakeOf("Ground") };
}

/** What the place in hand is good for, or why not. Below the place, or as close to that as the towers' own tags leave room, and never under one. */
void SRoundScreens::SaySpot(const FPainter& P) const
{
	if (SpotSays.Text.IsEmpty()) return;
	// At 720p rounded glyph widths add up over a long goal and savings line.
	const float TextWidth = Measure(SpotSays.Text, Font(EFont::Bold, 27)).X;
	const FVector2f Mid = SpotSays.Mid, Size(TextWidth * (Scale < 1.f ? 1.08f : 1.f) + 52.f, 58.f);
	const FBox2f Within(FVector2f(20.f, 220.f), FVector2f(FMath::Max(W - Size.X - 20.f, 20.f), MapBottom() - 68.f)); // between the signs above and the line above the cards
	TArray<FBox2f> Taken;
	for (const FBox2f& B : TagBoxes) Taken.Add(FBox2f(B.Min - Size - FVector2f(13.f, 13.f), B.Max + FVector2f(13.f, 13.f)));
	Taken.Add(FBox2f(Mid - FVector2f(44.f, 110.f) - Size, Mid + FVector2f(44.f, 44.f))); // the place itself, and the duck on it
	const FVector2f Want(FMath::Clamp(Mid.X - Size.X * .5f, Within.Min.X, Within.Max.X), FMath::Clamp(Mid.Y + 48.f, Within.Min.Y, Within.Max.Y));
	FVector2f At = Want;
	if (!SignRoom::Nearest(Want, Within, Taken, At)) At = Want;
	At.X += SpotSays.Shake;
	P.Plate(SpotSays.bGood ? EPlate::Navy : EPlate::Red, At, Size);
	P.Text(SpotSays.Text, At + FVector2f(26, 11), EFont::Bold, 27);
}

ATowerActor* SRoundScreens::BuildOnSite(int32 Site, FName Type)
{
	// A special square follows the rules of open ground, so nobody builds over the parked car.
	const FTowerSite& S = Round->Map().Sites[Site];
	if (TowerSquares::Of(S) == TowerSquares::None || !FBuildRules::bAnywhere || !FBuildRules::Knows(*Round)) return Round->Build(Site, Type);
	return Round->BuildAt(FBuildRules::Check(*Round, FVector2f(S.Where.X, S.Where.Y), Type), Type);
}

void SRoundScreens::ChooseSite(int32 Site)
{
	Chosen = nullptr; bGroup = false;
	bHeld = false;
	if (Pick.IsNone()) { Pad = Site; Spots.Focus(FName(*(TEXT("Card") + (Round->TowerKinds().Num() ? Round->TowerKinds()[0].ToString() : FString())))); return; }
	if (BuildOnSite(Site, Pick)) { AfterBuild(Round->TowerAt(Site)); }
	else Shake(FName(*(TEXT("Card") + Pick.ToString())));
}

void SRoundScreens::ChooseCard(FName Type)
{
	Chosen = nullptr; bGroup = false; bPinned = false;
	const FTowerInfo* I = FGameData::Get().Tower(Type);
	if (!I || FClam::Purse(*Round) < I->BuildXp) { Shake(FName(*(TEXT("Card") + Type.ToString()))); return; }
	if (Fingers::Used() && FBuildRules::bAnywhere && FBuildRules::Knows(*Round))
	{
		// It goes where somebody has just tapped, or else to the good place closest to the middle, and waits for the tick there.
		if (Pick == Type && !bHeld && Pad == INDEX_NONE) { Pick = NAME_None; bPlaced = false; return; }
		const bool bStays = bPlaced && !Pick.IsNone();
		Pick = Type;
		if (bHeld) { PlaceAt = HeldAt; PlaceOn = INDEX_NONE; }
		else if (Round->Map().Sites.IsValidIndex(Pad)) { PlaceAt = FVector2f(Round->Map().Sites[Pad].Where.X, Round->Map().Sites[Pad].Where.Y); PlaceOn = Pad; }
		else if (!bStays)
		{
			PlaceAt = FVector2f(LookAt.X, LookAt.Y); PlaceOn = INDEX_NONE;
			float Near = MAX_flt;
			for (int32 i = 0; i < Round->Map().OwnSites; ++i)
			{
				const FVector2f Is(Round->Map().Sites[i].Where.X, Round->Map().Sites[i].Where.Y);
				if (const float Far = FVector2f::DistSquared(Is, FVector2f(LookAt.X, LookAt.Y)); Far < Near && FBuildRules::Check(*Round, Is, Type).bOk) { Near = Far; PlaceAt = Is; PlaceOn = i; }
			}
		}
		bHeld = false; Pad = INDEX_NONE; bPlaced = true;
		return;
	}
	if (bHeld) { if (!BuildHere(Type)) Shake(FName(*(TEXT("Card") + Type.ToString()))); return; }
	if (Pad != INDEX_NONE) { const int32 S = Pad; if (BuildOnSite(S, Type)) { AfterBuild(Round->TowerAt(S)); } return; }
	Pick = Pick == Type ? NAME_None : Type;
	if (Pick.IsNone()) return;
	int32 Best = INDEX_NONE;
	// The mouse only finds the special squares, the keys and the stick also the good places between them.
	const bool bOnlySpecial = bMouse && FBuildRules::bAnywhere;
	for (int32 i = 0; i < Round->Map().OwnSites; ++i) if (!Round->TowerAt(i) && !(bOnlySpecial && TowerSquares::IsQuiet(Round->Map().Sites[i])) && (Best == INDEX_NONE || FVector::DistSquared2D(Round->Map().Sites[i].Where, LookAt) < FVector::DistSquared2D(Round->Map().Sites[Best].Where, LookAt))) Best = i;
	if (Best != INDEX_NONE) Spots.Focus(SpotId(TEXT("Pad"), Best));
}

void SRoundScreens::Select(ATowerActor* T, int32 Path) { Chosen = T; bAllTiers = true; bReturnQuick = bGroup = false; if (T) FrameTower(*T); SubPath = Path; SubTier = T ? FMath::Max(NextTier(*T, Path), 1) : 1; }

namespace
{
	/**
	 * The upgrade page of a tower, 1126 x 1036 design pixels, from the top. Its texts come from tables, so each one gets a box and never leaves it:
	 * it breaks into as many lines as fit, and only gets smaller when that isn't enough.
	 * A tile's white frame reaches 16 px beyond the tile, so everything around the tiles keeps at least that far away.
	 */
	namespace PageRoom
	{
		constexpr float Rows[2] = { 130.f, 392.f }, Detail = 654.f, Choice = 846.f;
		/** Inside a row: what the path is for, then its six tiles. */
		constexpr float Says = 68.f, Tiles = 88.f, TileHigh = 152.f, Strip = 96.f;
	}

	/** Does it fit into so many lines, when it only breaks at spaces like FPainter::Wrapped? */
	bool FitsIn(const FString& S, float Width, int32 Lines, EFont Face, float Px)
	{
		TArray<FString> Words;
		S.ParseIntoArray(Words, TEXT(" "));
		const FSlateFontInfo F = Font(Face, Px);
		FString Row;
		int32 Used = 1;
		for (const FString& Word : Words)
		{
			const FString Try = Row.IsEmpty() ? Word : Row + TEXT(" ") + Word;
			if (Measure(Try, F).X <= Width) { Row = Try; continue; }
			if (Row.IsEmpty() || ++Used > Lines || Measure(Word, F).X > Width) return false;
			Row = Word;
		}
		return true;
	}

	/** The largest size, from Big down, at which it fits into so many lines. */
	float FitPx(const FString& S, float Width, int32 Lines, EFont Face, float Big, float Least = 12.f)
	{
		float Px = Big;
		while (Px > Least && !FitsIn(S, Width, Lines, Face, Px)) Px -= 1.f;
		return FMath::Max(Px, Least);
	}
}

void SRoundScreens::RangeMap(const FPainter& P, const ATowerActor& T) const
{
	const FVector Centre = FShore::Middle(T);
	const float Current = FMax::Reach(T), Next = PreviewRadius(T);
	const float Start = FullBoard() && bLeftSide ? 1180.f : 30.f, Wide = FullBoard() ? W - 1210.f : RackWidth() - 60.f;
	const FLinearColor Mint = Hex(0x53FFCE);
	const bool bGrowing = Growing.Get() == &T && Now - GrowthAt < GrowSeconds && !FGameSettings::Live.bCalm;
	const float Shown = bGrowing ? FMath::Lerp(FromRadius, Current, EaseOut(float((Now - GrowthAt) / GrowSeconds))) : Current;
	const auto Ring = [&](float Radius, bool bDashed)
	{
		if (!BuildFraming::LocalRadius(Radius)) return;
		TArray<FVector2f> Points;
		for (int32 I = 0; I <= 120; ++I)
		{
			const float A = I * PI / 60.f;
			FVector2f Screen;
			if (!Project(Centre + FVector(FMath::Cos(A) * Radius, FMath::Sin(A) * Radius, 0), Screen)) return;
			Points.Add(Screen);
		}
		if (!bDashed)
		{
			P.Shape(Points, Mustard.CopyWithNewOpacity(.12f));
			P.Line(Points, Ink.CopyWithNewOpacity(.72f), 9.f);
			P.Line(Points, Mustard, 5.f);
		}
		else for (int32 I = 0; I < 120; I += 4)
		{
			const TArray<FVector2f> Dash{ Points[I], Points[I + 1], Points[I + 2] };
			P.Line(Dash, Ink, 8.f); P.Line(Dash, Mint, 4.f);
		}
	};
	Ring(Shown, false);
	if (Next > Shown + 1.f) Ring(Next, true);
	if (bCompare && !FullBoard()) return;
	const float KeyW = FMath::Min(Wide * .52f, 336.f);
	const FVector2f Key(Start + Wide - KeyW, 26.f);
	P.Plate(EPlate::Navy, Key, { KeyW, 114 });
	const FString Range = FString::Printf(TEXT("Range  %.1f m"), Current * .01f);
	P.Text(Range, Key + FVector2f(24, 13), EFont::Black, FitPx(Range, KeyW - 48.f, 1, EFont::Black, 31.f), Mustard);
	const FString Delta = Next > Current + 1.f ? FString::Printf(TEXT("+%.1f m   to %.1f m"), (Next - Current) * .01f, Next * .01f)
		: bGrowing ? FString::Printf(TEXT("+%.1f m gained"), (Current - FromRadius) * .01f) : TEXT("Current reach");
	P.Text(Delta, Key + FVector2f(24, 62), EFont::ExtraBold, FitPx(Delta, KeyW - 48.f, 1, EFont::ExtraBold, 27.f), Next > Current || bGrowing ? Mint : Cream);
	if (!bMergeHints || !FullBoard()) return;
	ATowerActor* Mate = nullptr; FMergeInfo Recipe;
	if (SubTier <= T.Tier[SubPath] && MergedTowers::Offered(*Round, T, Mate, Recipe) && FClam::Purse(*Round) >= MergedTowers::Price(*Round)) return;
	const FString Hint = MergedTowers::Hint(*Round, T);
	if (Hint.IsEmpty()) return;
	const FVector2f At(Start, H - 128.f);
	P.Plate(EPlate::Navy, At, { Wide, 104 });
	P.Wrapped(Hint, At + FVector2f(24, 17), Wide - 48.f, EFont::ExtraBold, FitPx(Hint, Wide - 48.f, 2, EFont::ExtraBold, 27.f), Cream, 1.14f);
}

/** The tower in hand on a special square: its three meters like beside an upgrade, and in gold what the square adds. The sign says against whom. */
void SRoundScreens::SquareGain(const FPainter& P)
{
	if (Pick.IsNone() || Chosen.IsValid()) return;
	const FString On = Spots.Current.ToString();
	const int32 Site = OnGround() || bHeld ? Aim.Square : On.StartsWith(TEXT("Pad")) && (!bMouse || bOver) ? FCString::Atoi(*On.Mid(3)) : INDEX_NONE;
	const FRoadMap& Map = Round->Map();
	const int32 Kind = Map.Sites.IsValidIndex(Site) && !Round->TowerAt(Site) ? TowerSquares::Of(Map.Sites[Site]) : TowerSquares::None;
	const FTowerLook* M = FindLook(Pick);
	FVector2f Mid;
	if (Kind == TowerSquares::None || !M || !TowerSquares::Helps(Kind, Pick) || !Project(Map.Sites[Site].Where + FVector(0, 0, 60), Mid)) return;
	struct FRow { FString Name; float Was, Then; FString Value; };
	TArray<FRow, TInlineAllocator<4>> Rows;
	const float More = 1.f + TowerSquares::Amount(Kind);
	bool bShown = false;
	for (int32 I = 0; I < 3; ++I)
	{
		const FString Name = M->Meters[I];
		// Only what really grows there: see TowerSquares::Grip().
		static const TSet<FString> Grips = { TEXT("Damage"), TEXT("Push"), TEXT("Slow"), TEXT("Freeze time"), TEXT("Wind"), TEXT("Lure"), TEXT("Fire"), TEXT("Boost") };
		const bool bGrows = Kind == TowerSigns::Far ? Name == TEXT("Reach") : (Kind == TowerSigns::Crowds || Kind == TowerSigns::Strong || Kind == TowerSigns::Flyers) && Grips.Contains(Name);
		Rows.Add({ Name, float(M->Base[I]), M->Base[I] * (bGrows ? More : 1.f), FString() });
		bShown |= bGrows;
	}
	// What no meter of this tower shows stands there as what it really is.
	if (!bShown)
	{
		const float Metres = FGameData::Get().TowerStats(Pick, 0, 0).FindRef("Range");
		Rows.Add({ Kind == TowerSigns::Far ? TEXT("Reach") : Kind == TowerSigns::Slow ? TEXT("Slow") : Kind == TowerSquares::Xp ? TEXT("Saves") : TEXT("Damage"), 0.f, 0.f,
			Kind == TowerSigns::Far && Metres > 0.f ? FString::Printf(TEXT("%.0f m to %.0f m"), Metres, Metres * More) : TowerSquares::Short(Kind) });
	}
	const FVector2f Box(318.f, 26.f + 27.f * Rows.Num());
	const bool bLeft = Mid.X + 52.f + Box.X > RackWidth() - 12.f;
	const FVector2f At(bLeft ? Mid.X - 52.f - Box.X : Mid.X + 52.f, FMath::Clamp(Mid.Y - Box.Y - 16.f, 130.f, MapBottom() - Box.Y - 70.f));
	// The longer XP and slow descriptions need the same clearance as the towers themselves.
	TagBoxes.Add(FBox2f(At, At + Box));
	P.Plate(EPlate::Navy, At, Box);
	TowerSquares::Draw(P, Kind, At + FVector2f(34, Box.Y * .5f), 21.f);
	for (int32 I = 0; I < Rows.Num(); ++I)
	{
		const FRow& R = Rows[I];
		const FVector2f L = At + FVector2f(66, 12.f + I * 27.f);
		P.Text(R.Name, L, EFont::ExtraBold, FitPx(R.Name, 72.f, 1, EFont::ExtraBold, 19));
		if (!R.Value.IsEmpty()) { P.Text(R.Value, L + FVector2f(78, -2), EFont::Black, 21, Mustard); continue; }
		for (int32 K = 0; K < 10; ++K)
		{
			P.Fill(L + FVector2f(78.f + 15.f * K, 5), { 12, 14 }, K < R.Was ? Cream : Ink, 3);
			// A quarter of three is less than one step, so a step can be filled in part.
			if (const float Part = FMath::Clamp(R.Then - K, 0.f, 1.f) - FMath::Clamp(R.Was - K, 0.f, 1.f); Part > 0.f) P.Fill(L + FVector2f(78.f + 15.f * K + 12.f * FMath::Clamp(R.Was - K, 0.f, 1.f), 5), { FMath::Max(12.f * Part, 4.f), 14 }, Mustard, 2);
		}
	}
}

/** Both panels use the same ten-point ratings. Never advertise an increase on a closed path. */
void SRoundScreens::CompareMeters(const FPainter& P, const ATowerActor& T, FVector2f At, int32 Path, int32 Tier, float PhoneWide) const
{
	const FTowerLook* M = FindLook(T.Info->Name);
	if (!M) return;
	for (int32 I = 0; I < 3; ++I)
	{
		const int32 Was = TowerMeter(*M, T, I, T.Tier[0], T.Tier[1]);
		const int32 Then = T.CanReach(Path, Tier) ? FMath::Max(Was, TowerMeter(*M, T, I, Path == 0 ? Tier : T.Tier[0], Path == 1 ? Tier : T.Tier[1])) : Was;
		if (PhoneWide > 0.f)
		{
			// The same on a phone, big enough to read there.
			const FVector2f Line = At + FVector2f(0, I * 32.f);
			const float Bar = (PhoneWide - 118.f) / 10.f;
			P.Text(M->Meters[I], Line, EFont::ExtraBold, FitPx(M->Meters[I], 110.f, 1, EFont::ExtraBold, 27));
			for (int32 K = 0; K < 10; ++K) P.Fill(Line + FVector2f(118.f + Bar * K, 7), { Bar - 3.f, 20 }, K < Was ? Cream : K < Then ? Mustard : Ink, 3);
			continue;
		}
		const FVector2f L = At + FVector2f(1, I * 23.f);
		P.Text(M->Meters[I], L, EFont::ExtraBold, FitPx(M->Meters[I], 72.f, 1, EFont::ExtraBold, 19));
		for (int32 K = 0; K < 10; ++K) P.Fill(L + FVector2f(81.f + 15.f * K, 5), { 12, 14 }, K < Was ? Cream : K < Then ? Mustard : Ink, 3);
	}
}

void SRoundScreens::HoverRange(const FPainter& P, const ATowerActor& T) const
{
	const FVector Centre = FShore::Middle(T);
	const float ReachCm = FMax::Reach(T);
	TArray<FVector2f> Points;
	for (int32 I = 0; I <= 96; ++I)
	{
		const float A = I * PI / 48.f;
		FVector2f Screen;
		if (!Project(Centre + FVector(FMath::Cos(A) * ReachCm, FMath::Sin(A) * ReachCm, 0), Screen)) return;
		Points.Add(Screen);
	}
	P.Line(Points, Ink, 6.f); P.Line(Points, Mustard, 3.f);
}

void SRoundScreens::TierStats(const FPainter& P, const ATowerActor& T, FVector2f At, bool bSmall, bool bPreview, int32 PreviewPath, int32 PreviewTier) const
{
	const FTowerLook* M = FindLook(T.Info->Name);
	if (!M) return;
	const bool bGainShown = bPreview && T.CanReach(PreviewPath, PreviewTier);
	for (int32 I = 0; I < 3; ++I)
	{
		const int32 Was = TowerMeter(*M, T, I, T.Tier[0], T.Tier[1]);
		const int32 Then = bGainShown ? FMath::Max(Was, TowerMeter(*M, T, I, PreviewPath == 0 ? PreviewTier : T.Tier[0], PreviewPath == 1 ? PreviewTier : T.Tier[1])) : Was;
		const FVector2f L = At + FVector2f(0, I * (bSmall ? 32.f : 31.f));
		const float Px = bSmall ? FitPx(M->Meters[I], 88.f, 1, EFont::ExtraBold, 22.f) : 26.f;
		P.Text(M->Meters[I], L + FVector2f(0, -4), EFont::ExtraBold, Px);
		if (bSmall) P.Text(FString::FromInt(Was), L + FVector2f(108, -4), EFont::Black, 21, Cream, EAlign::Right);
		for (int32 K = 0; K < 10; ++K)
		{
			FLinearColor Col = K < Was ? Cream : K < Then ? Mustard : bSmall ? NavyLight : Ink;
			if (!bSmall && K >= Was && K < Then) Col.A = .65f + .35f * Beat(Now * 7.0);
			const float X = bSmall ? 118.f + K * 17.f : 154.f + K * 29.4f;
			P.Fill(L + FVector2f(X, 3), bSmall ? FVector2f(14, 16) : FVector2f(25.4f, 21), Col, 4);
		}
		if (Then > Was) P.Text(FString::Printf(TEXT("+%d"), Then - Was), L + FVector2f(bSmall ? 298 : 460, -4),
			EFont::Black, bSmall ? 22 : 26, Mustard);
	}
}

void SRoundScreens::Board(FPainter& P)
{
	const FKeyName KeyBack = FGameSettings::Get().Hint(EAct::Back);
	ATowerActor& T = *Chosen;
	const FTowerInfo& I = *T.Info;
	const float Rise = EaseOut(FMath::Clamp((Now - OpenedAt) / .28f, 0.f, 1.f));
	const FVector2f At(bLeftSide ? 26.f : W - 26.f - 1126.f, 22.f + (1.f - Rise) * 40.f);
	P.Plate(EPlate::Navy, At, { 1126, 1036 });
	P.Outlined(At + FVector2f(34, 34), { 86, 68 }, Teal, 9, 4, Cream);
	P.Text(TowerNumber(I.Name), At + FVector2f(77, 41), EFont::Sign, 40, Cream, EAlign::Center);
	const float CW = Measure(TEXT("Close"), Font(EFont::Sign, 26)).X, KW = FPainter::KeyWidth(KeyBack, P.bPad), BW = CW + KW + 54;
	const FVector2f C(At.X + 1096 - BW, At.Y + 38);
	// The name and the sentence end before the Close button and its frame. A sentence that is too long for one line gets two, and the name moves up for it.
	const float ToolsAt = C.X - 309.f;
	WalletSwitch(P, { ToolsAt, At.Y + 14 }, 287);
	SellButton(P, { ToolsAt, At.Y + 72 }, 287);
	const float HeadWide = ToolsAt - 18.f - (At.X + 142.f), OnePx = FitPx(I.What, HeadWide, 1, EFont::Bold, 28.f, 25.f);
	const bool bOneLine = FitsIn(I.What, HeadWide, 1, EFont::Bold, OnePx);
	P.Text(I.DisplayName, At + FVector2f(142, bOneLine ? 26.f : 12.f), EFont::Sign, FitPx(I.DisplayName, HeadWide, 1, EFont::Sign, bOneLine ? 46.f : 42.f));
	if (bOneLine) P.Text(I.What, At + FVector2f(142, 82), EFont::Bold, OnePx);
	else P.Wrapped(I.What, At + FVector2f(142, 62), HeadWide, EFont::Bold, FitPx(I.What, HeadWide, 2, EFont::Bold, 25.f), Cream, 1.1f);
	if (Spots.Is("Close")) P.FocusRing(C, { BW, 66 });
	P.Plate(EPlate::Cream, C, { BW, 66 }); P.Key(KeyBack, C + FVector2f(16, 11)); P.Text(TEXT("Close"), C + FVector2f(32 + KW, 14), EFont::Sign, 26, Ink);
	Spots.Add({ "Close", C, { BW, 66 }, [this] { Close(); } });
	Wallet(P, bLeftSide ? 1180.f : 30.f);

	for (const int32 Path : { 0, 1 }) PathRow(P, T, Path, At + FVector2f(30, PageRoom::Rows[Path]));

	// What the chosen tier does
	const FUpgradeInfo& U = I.Upgrades[SubPath][SubTier - 1];
	const FVector2f D = At + FVector2f(30, PageRoom::Detail);
	P.Outlined(D, { 176, 176 }, Hex(0xA9D3EE), 14); P.Fill(D + FVector2f(0, 116), { 176, 60 }, Hex(0xEBD9AE), 12); P.Fill(D + FVector2f(0, 116), { 176, 24 }, Hex(0xEBD9AE));
	P.Standing(TowerPicture(I.Name, SubPath, SubTier), D + FVector2f(6, 6), { 164, 165 });
	// Its name across the top, then what it does on the left and the bars on the right.
	const FVector2f R = D + FVector2f(200, 0);
	P.Text(U.DisplayName, R + FVector2f(0, -8), EFont::Sign, FitPx(U.DisplayName, 866.f, 1, EFont::Sign, 37.f));
	const FString What = T.UpgradeText(SubPath, SubTier);
	P.Wrapped(What, R + FVector2f(0, 44), 344, EFont::Bold, FitPx(What, 344.f, 3, EFont::Bold, 28.f), Cream, 1.12f);
	TierStats(P, T, R + FVector2f(366, 48.f), false, true, SubPath, SubTier);
	if (SubTier == 3 && NextTier(T, SubPath) == 3 && !AEndless::BothPaths(Round))
	{
		const FString Locks = FString::Printf(TEXT("Makes %s the main path. %s then stops at tier 2."), *PathName(I, SubPath), *PathName(I, 1 - SubPath));
		P.Piece(TEXT("lock"), R + FVector2f(0, 146), { 30, 30 });
		P.Text(Locks, R + FVector2f(42, 145), EFont::ExtraBold, FitPx(Locks, 824.f, 1, EFont::ExtraBold, 26.f), Mustard);
	}
	Choice(P, T, At + FVector2f(30, PageRoom::Choice));
	RangeMap(P, T);
	CarMarker(P, BuildFraming::PanelSpace(W, H, bLeftSide));
}

void SRoundScreens::PathRow(FPainter& P, ATowerActor& T, int32 Path, FVector2f At)
{
	const FTowerInfo& I = *T.Info;
	const FLinearColor Col = PathColor(I.Name, Path);
	const FString Name = PathName(I, Path);
	const float NW = Measure(Name, Font(EFont::Sign, 29)).X + 32;
	using namespace PageRoom;
	const FVector2f Badge = At + FVector2f(0, (Says - 44.f) * .5f);
	P.Outlined(Badge, { NW, 44 }, Col, 9, 3); P.Text(Name, Badge + FVector2f(16, 2), EFont::Sign, 29);
	// What the path is for, beside its name and before anything is bought: up to two lines in the middle of the row. Without a line in the table, the few words from before.
	const FString Line = FPathLines::bOn ? FPathLines::Of(I.Name, I.Paths[Path]) : FString(), For = Line.IsEmpty() ? FString(LookOf(I.Name).Path[Path].What) : Line;
	const float ForWide = 1062.f - NW - 18.f, ForPx = FitPx(For, ForWide, 2, EFont::Bold, FPathLines::Size), Leading = 1.1f;
	const float ForHigh = ForPx * Leading * (FitsIn(For, ForWide, 1, EFont::Bold, ForPx) ? 1.f : 2.f);
	P.Wrapped(For, At + FVector2f(NW + 18.f, (Says - ForHigh) * .5f - 2.f), ForWide, EFont::Bold, ForPx, Cream, Leading);
	const float Half = Tiles + TileHigh * .5f;
	P.Fill(At + FVector2f(10, Half - 15.f), { 1036, 30 }, Ink, 8);
	if (T.Tier[Path]) P.Fill(At + FVector2f(14, Half - 11.f), { FMath::Min(1.f, (T.Tier[Path] - .5f) / 6.f + .08f) * 1028.f, 22 }, Col, 5);
	const bool bShut = T.Tier[1 - Path] > 2 && !AEndless::BothPaths(Round);
	for (int32 i = 0; i < 6; ++i)
	{
		const int32 N = i + 1;
		const bool bOwn = N <= T.Tier[Path], bNext = N == NextTier(T, Path), bClosed = bShut && N > 2 && !bOwn, bBig = N % 3 == 0;
		const FName Id = SpotId(TEXT("Tier"), Path * 10 + N);
		const FVector2f A = At + FVector2f(i * 180.f, Tiles), Size(168, TileHigh);
		const bool bOn = Spots.Is(Id) || (SubPath == Path && SubTier == N);
		const bool bGoal = T.Goals[Path] == N, bOnTheWay = N > T.Tier[Path] && N <= T.Goals[Path];
		if (bOnTheWay && !bNext && !bOn) P.Fill(A - FVector2f(8, 8), Size + FVector2f(16, 16), Purple, 22);
		if (bNext && !bOn) { P.Fill(A - FVector2f(12, 12), Size + FVector2f(24, 24), Ink, 26); P.Fill(A - FVector2f(9, 9), Size + FVector2f(18, 18), Mustard, 23); }
		if (bOn) P.FocusRing(A, Size, 14, Cream);
		const FLinearColor Dim = bClosed ? FLinearColor(.45f, .45f, .45f) : !bOwn && !bNext ? FLinearColor(.78f, .78f, .78f) : FLinearColor::White;
		P.Outlined(A, Size, Hex(0xA9D3EE) * Dim, 14); P.Fill(A + FVector2f(0, Strip - 38.f), { 168, 42 }, Hex(0xEBD9AE) * Dim);
		P.Standing(TowerPicture(I.Name, Path, N), A + FVector2f(4, 2), { 160, Strip - (bBig ? 0.f : 4.f) }, Dim);
		const FLinearColor Band = bOwn ? Col : bNext ? Mustard : bClosed ? Hex(0x33424F) : NavyLight;
		P.Fill(A + FVector2f(0, Strip), { 168, TileHigh - Strip }, Band, 14); P.Fill(A + FVector2f(0, Strip), { 168, 22 }, Band);
		const FString& Dn = I.Upgrades[Path][i].DisplayName;
		const FLinearColor Tx = bNext && !bOwn ? Ink : bClosed ? Hex(0xA9B6BF) : Cream;
		if (Measure(Dn, Font(EFont::ExtraBold, 24)).X > 158) P.Wrapped(Dn, A + FVector2f(5, Strip + 1.f), 158, EFont::ExtraBold, 24, Tx, 1.f, EAlign::Center); else P.Text(Dn, A + FVector2f(84, Strip + 12.f), EFont::ExtraBold, 24, Tx, EAlign::Center);
		const float Nr = bBig ? 24.f : 20.f; const FVector2f Nc = A + FVector2f(-7 + Nr, -9 + Nr);
		P.Circle(Nc, Nr + 3, Ink); P.Circle(Nc, Nr, Cream); P.Circle(Nc, Nr - 3, bBig ? Col : Navy);
		P.Text(FString::FromInt(N), Nc - FVector2f(0, bBig ? 19 : 16), EFont::Black, bBig ? 31 : 26, Cream, EAlign::Center);
		if (bOwn) P.Piece(TEXT("check"), A + FVector2f(132, -8), { 42, 42 });
		else if (bGoal) { P.Outlined(A + FVector2f(84, -12), { 90, 36 }, Purple, 9, 3, Cream); P.Text(TEXT("GOAL"), A + FVector2f(129, -9), EFont::Sign, 23, Cream, EAlign::Center); }
		else if (!bClosed) P.Text(Number(TilePrice(T, Path, N)), A + FVector2f(162, 2), EFont::Black, 25, Cream, EAlign::Right, 4);
		// The tier from which this tower hits flyers, on the path that brings it. Gone when that path is closed.
		if (FFlyerFacts::bSymbol && !bClosed && FFlyerFacts::TierOnPath(I.Name, Path) == N) FFlyerFacts::Kite(P, A + FVector2f(144, Strip - 28.f), 24);
		// A small duck inside the picture: above the tile it would sit on the path's name and what it's for.
		FSpot Tile{ Id, A, Size, [this, Path, N] { ChooseTier(Path, N); } };
		Tile.DuckAt = bClosed ? FVector2f(120.f, 4.f) : FVector2f(2.f, Strip - 44.f); // a closed row has its banner below that
		Tile.DuckSize = .62f;
		Spots.Add(MoveTemp(Tile));
		if (Spots.Is(Id)) { SubPath = Path; SubTier = N; }
	}
	if (bShut)
	{
		const FPainter Q = P.Group(At + FVector2f(350, Half - 20.f), { 716, 40 }, 1.f, -1.2f);
		Q.Fill({ -4, -4 }, { 724, 48 }, Ink); Q.Hazard({ 0, 0 }, { 716, 40 });
		const FString S = FString::Printf(TEXT("Closed. %s is this tower's main path"), *PathName(I, 1 - Path));
		const float SW = Measure(S, Font(EFont::ExtraBold, 27)).X;
		Q.Fill({ 358 - SW * .5f - 46, -5 }, { SW + 72, 50 }, Ink, 7); Q.Piece(TEXT("lock"), { 358 - SW * .5f - 30, 6 }, { 26, 28 }); Q.Text(S, { 358 - SW * .5f + 6, 3 }, EFont::ExtraBold, 27);
		P.Layer = Q.Layer;
	}
}

void SRoundScreens::Choice(FPainter& P, ATowerActor& T, FVector2f At)
{
	const FTowerInfo& I = *T.Info;
	const int32 Next = NextTier(T, SubPath);
	const auto Price = [&](FVector2f Right, int32 N, const FLinearColor& C, bool bStruck = false)
	{
		const float Wd = P.Text(Number(N), Right, EFont::Black, 52, C, EAlign::Right);
		P.Piece(TEXT("xp-star"), Right + FVector2f(-Wd - 56, 6), { 50, 50 });
		if (bStruck) P.Fill(Right + FVector2f(-Wd - 4, 32), { Wd + 8, 5 }, C);
	};
	const auto Wide = [&](EPlate Kind, const FString& Title, const FString& Under, int32 Cost, FName Id, TFunction<void()> Act)
	{
		if (!Id.IsNone() && Spots.Is(Id)) P.FocusRing(At, { 1066, 166 }, 18, Cream);
		const FVector2f A = At + FVector2f(Id.IsNone() ? 0.f : ShakeOf(Id), 0);
		const FLinearColor C = Kind == EPlate::Mustard ? Ink : Cream;
		P.Plate(Kind, A, { 1066, 166 });
		P.Text(Title, A + FVector2f(26, 22), EFont::Sign, 34, C);
		if (Cost >= 0) Price(A + FVector2f(1040, 12), Cost, C);
		P.Wrapped(Under, A + FVector2f(26, 82), 1010, EFont::ExtraBold, 27, C, 1.15f);
		if (Act) Spots.Add({ Id, At, { 1066, 166 }, MoveTemp(Act), true });
	};
	if (T.bTowed)
	{
		Wide(EPlate::Navy, TEXT("On the tow truck's hook"), TEXT("Set it down wherever a tower may stand. It keeps everything it has."), -1, NAME_None, {});
		return;
	}
	if (T.IsKnockedOut())
	{
		const int32 Cost = Round->RepairPrice(T);
		Wide(EPlate::Red, TEXT("Fix this tower"), FString::Printf(TEXT("Surfers knocked it out. Or park next to it for %d seconds and it's free."), FMath::RoundToInt(Round->Rule("DriveRepairSeconds"))), Cost, "Fix", [this, &T] { BuyRepair(T); });
		return;
	}
	if (SubTier <= T.Tier[SubPath])
	{
		ATowerActor* Other = nullptr; FMergeInfo Becomes;
		if (const ATowerActor* Whole = MergedTowers::Whole(*Round, T))
		{
			const FString MergedPic = MergedPicture(Whole->Info->Name);
			P.Plate(EPlate::Teal, At, { 1066, 166 });
			float TextX = 26.f;
			if (!MergedPic.IsEmpty())
			{
				P.Circle(At + FVector2f(102, 83), 66, Ink.CopyWithNewOpacity(.22f));
				P.Standing(MergedPic, At + FVector2f(14, -10), { 176, 176 });
				TextX = 208.f;
			}
			const FString BadgeText = TEXT("MERGED TOWER");
			const float PillW = Measure(BadgeText, Font(EFont::Sign, 22)).X + 34.f;
			P.Outlined(At + FVector2f(1040.f - PillW, 22.f), { PillW, 38.f }, Mustard, 10, 3);
			P.Text(BadgeText, At + FVector2f(1040.f - PillW * .5f, 26.f), EFont::Sign, 22, Ink, EAlign::Center);
			const float MaxTitleW = 1020.f - PillW - TextX;
			const float TitlePx = FMath::Min(36.f, 36.f * MaxTitleW / FMath::Max(Measure(Whole->Info->DisplayName, Font(EFont::Sign, 36)).X, 1.f));
			P.Text(Whole->Info->DisplayName, At + FVector2f(TextX, 18.f), EFont::Sign, TitlePx, Mustard);
			P.Wrapped(Whole->Info->What + TEXT("."), At + FVector2f(TextX, 76.f), 1040.f - TextX, EFont::ExtraBold, 26, Cream, 1.15f);
			return;
		}
		if (MergedTowers::Offered(*Round, T, Other, Becomes))
		{
			if (Spots.Is("Merge")) P.FocusRing(At, { 1066, 166 }, 18, Cream);
			const FVector2f OfferAt = At + FVector2f(ShakeOf("Merge"), 0);
			P.Plate(EPlate::Mustard, OfferAt, { 1066, 166 });
			const FString PicA = TowerPicture(T), PicB = Other ? TowerPicture(*Other) : FString(), MergedPic = MergedPicture(Becomes.Name);
			const bool bHasHalves = !PicA.IsEmpty() || !PicB.IsEmpty();
			float TextX = 26.f;
			if (bHasHalves)
			{
				if (!PicA.IsEmpty()) P.Standing(PicA, OfferAt + FVector2f(16, 26), { 84, 114 });
				if (!PicA.IsEmpty() && !PicB.IsEmpty()) P.Text(TEXT("+"), OfferAt + FVector2f(112, 60), EFont::Sign, 34, Ink, EAlign::Center);
				if (!PicB.IsEmpty()) P.Standing(PicB, OfferAt + FVector2f(124, 26), { 84, 114 });
				P.Fill(OfferAt + FVector2f(214, 79), { 14, 10 }, Ink, 2);
				P.Shape(TArray<FVector2f>{ OfferAt + FVector2f(226, 70), OfferAt + FVector2f(242, 84), OfferAt + FVector2f(226, 98) }, Ink);
				TextX = 254.f;
			}
			if (!MergedPic.IsEmpty())
			{
				const float IconX = bHasHalves ? 246.f : 16.f;
				P.Fan(OfferAt + FVector2f(IconX + 91.f, 83.f), 90.f, 12, FGameSettings::Live.bCalm ? 0.f : (float)Now * 18.f, Cream.CopyWithNewOpacity(.35f), 0.f);
				P.Standing(MergedPic, OfferAt + FVector2f(IconX, -12.f), { 182, 182 });
				TextX = IconX + 198.f;
			}
			const int32 Cost = MergedTowers::Price(*Round);
			Price(OfferAt + FVector2f(1040, 12), Cost, Ink);
			const FString TitleText = FString::Printf(TEXT("Merge into %s"), *Becomes.DisplayName);
			const float PriceWidth = Measure(Number(Cost), Font(EFont::Black, 52)).X + 68.f;
			const float MaxTitleW = FMath::Max(1040.f - PriceWidth - TextX - 14.f, 180.f);
			const float TitlePx = FMath::Min(34.f, 34.f * MaxTitleW / FMath::Max(Measure(TitleText, Font(EFont::Sign, 34)).X, 1.f));
			P.Text(TitleText, OfferAt + FVector2f(TextX, 20.f), EFont::Sign, TitlePx, Ink);
			P.Wrapped(FString::Printf(TEXT("With your %s. %s."), *Other->Info->DisplayName, *Becomes.What), OfferAt + FVector2f(TextX, 74.f), 1040.f - TextX, EFont::ExtraBold, 24, Ink, 1.12f);
			Spots.Add({ "Merge", At, { 1066, 166 }, [this, &T, Becomes] { MergeNow(T, Becomes); }, true });
			return;
		}
	}
	if (SubTier <= T.Tier[SubPath]) { Wide(EPlate::Teal, TEXT("You have this one"), Next ? FString::Printf(TEXT("Next on this path: %s."), *I.Upgrades[SubPath][Next - 1].DisplayName) : TEXT("This path is finished."), -1, NAME_None, nullptr); return; }
	// Closed for good, however many tiers below it are still open.
	const bool bNever = SubTier > 2 && T.Tier[1 - SubPath] > 2 && !AEndless::BothPaths(Round);
	if (bNever || !Next) { Wide(EPlate::Off, TEXT("This path is closed"), TEXT("A tower gets one main path. The other one stops at tier 2."), -1, NAME_None, nullptr); return; }
	if (SubTier != Next && !T.bFree)
	{
		P.Plate(EPlate::Off, At, { 502, 166 });
		P.Text(FString::Printf(TEXT("Get tier %d first"), SubTier - 1), At + FVector2f(26, 24), EFont::Sign, 29);
		Price(At + FVector2f(478, 12), TilePrice(T, SubPath, SubTier), Cream);
		P.Wrapped(FString::Printf(TEXT("Tiers go in order. %s is next."), *I.Upgrades[SubPath][Next - 1].DisplayName), At + FVector2f(26, 82), 452, EFont::ExtraBold, 27, Cream, 1.15f);
		P.Text(TEXT("or"), At + FVector2f(533, 62), EFont::Sign, 28, Cream, EAlign::Center);
		GoalSign(P, T, At + FVector2f(564, 0));
		return;
	}
	if (SubTier != Next) { Wide(EPlate::Off, FString::Printf(TEXT("Get tier %d first"), SubTier - 1), FString::Printf(TEXT("Tiers go in order. %s is next."), *I.Upgrades[SubPath][Next - 1].DisplayName), TilePrice(T, SubPath, SubTier), NAME_None, nullptr); return; }
	if (T.bFree)
	{
		const float Pulse = 1.f + .012f * Beat(Now * 6.0);
		const FPainter G = P.Group(At, { 632, 166 }, Pulse);
		if (Spots.Is("Free")) G.FocusRing({ 0, 0 }, { 632, 166 }, 18, Cream);
		G.Outlined({ 0, 0 }, { 632, 166 }, Purple, 18); G.Fill({ 6, 6 }, { 620, 154 }, Cream, 12); G.Fill({ 10, 10 }, { 612, 146 }, Purple, 8);
		G.Text(TEXT("Take it for free!"), { 26, 22 }, EFont::Sign, 34);
		G.Wrapped(TEXT("A gift for this tower. Pick any open tier. What it saved stays."), { 26, 80 }, 580, EFont::ExtraBold, 27, Cream, 1.15f);
		P.Layer = G.Layer;
		Spots.Add({ "Free", At, { 632, 166 }, [this] { TakeFree(); }, true });
		P.Plate(EPlate::Off, At + FVector2f(672, 0), { 394, 166 });
		P.Text(TEXT("Normal price"), At + FVector2f(698, 26), EFont::Sign, 28);
		Price(At + FVector2f(1040, 66), T.Price(SubPath), Cream, true);
		P.Text(TEXT("Keep your XP."), At + FVector2f(698, 112), EFont::ExtraBold, 27);
		return;
	}
	// Buy it now, or let the tower do it?
	const int32 Costs = T.Price(SubPath), Pays = T.Missing(SubPath), Have = FClam::Purse(*Round); // with her coupon, and with her credit
	const bool bCan = Pays == 0 || Have >= Pays;
	const FVector2f A = At + FVector2f(ShakeOf("Buy"), 0);
	const FLinearColor C = bCan ? Ink : Cream;
	if (Spots.Is("Buy")) P.FocusRing(A, { 502, 166 }, 18, Cream);
	P.Plate(bCan ? EPlate::Mustard : EPlate::Off, A, { 502, 166 });
	P.Text(bCan ? TEXT("Buy it now") : TEXT("Not enough XP"), A + FVector2f(26, 24), EFont::Sign, bCan ? 34 : 29, C);
	Price(A + FVector2f(478, 12), Costs, C);
	// Who pays what. The tower's savings always go first.
	const FString Who = Pays == 0 ? FString(TEXT("The tower pays all of it.")) : Pays < Costs ? FString::Printf(TEXT("The tower pays %s, you pay %s."), *Number(Costs - Pays), *Number(Pays)) : FString(TEXT("You pay all of it."));
	const FString Then = !bCan ? FString::Printf(TEXT("You have %s. You need %s more."), *Number(Round->Xp), *Number(Pays - Have)) : FString::Printf(TEXT("You keep %s."), *Number(Round->Xp - Pays));
	P.Text(Who, A + FVector2f(26, 78), EFont::ExtraBold, FitPx(Who, 452.f, 1, EFont::ExtraBold, 27.f), C);
	P.Text(Then, A + FVector2f(26, 116), EFont::ExtraBold, FitPx(Then, 452.f, 1, EFont::ExtraBold, 27.f), C);
	Spots.Add({ "Buy", At, { 502, 166 }, [this] { Buy(); }, true });
	P.Text(TEXT("or"), At + FVector2f(533, 62), EFont::Sign, 28, Cream, EAlign::Center);
	GoalSign(P, T, At + FVector2f(564, 0));
}

void SRoundScreens::GoalSign(FPainter& P, ATowerActor& T, FVector2f At)
{
	const bool bIs = T.Goals[SubPath] == SubTier;
	const FVector2f B = At + FVector2f(ShakeOf("Goal"), 0);
	if (Spots.Is("Goal")) P.FocusRing(B, { 502, 166 }, 18, Cream);
	P.Plate(bIs ? EPlate::Navy : EPlate::Teal, B, { 502, 166 });
	if (bIs) P.Outlined(B + FVector2f(6, 6), { 490, 154 }, Purple, 12, 0);
	const FKeyName KeyGoal = FGameSettings::Get().Hint(EAct::Goal);
	const float KW = FPainter::KeyWidth(KeyGoal, P.bPad);
	const FString Title = Fingers::Used() ? (bIs ? TEXT("Stop auto-upgrade") : TEXT("Auto-upgrade to here")) : bIs ? TEXT("Its goal. Remove?") : TEXT("Upgrade by itself");
	P.Text(Title, B + FVector2f(26, 24), EFont::Sign, FitPx(Title, 440.f - KW, 1, EFont::Sign, 34.f));
	P.Key(KeyGoal, B + FVector2f(478 - KW, 20));
	// Savings for the next step on this path, and what all steps up to here cost together
	const float NextCost = T.Price(SubPath);
	int32 Steps = 0, All = 0;
	for (int32 N = T.Tier[SubPath] + 1; N <= SubTier; ++N) { ++Steps; All += TilePrice(T, SubPath, N); }
	P.Bar(B + FVector2f(26, 76), { 452, 32 }, T.Bar / FMath::Max(NextCost, 1.f), bIs ? Mustard : Purple, 9, true);
	P.Text(FString::Printf(TEXT("saved %s / %s"), *Number(FMath::FloorToInt(T.Bar)), *Number(FMath::RoundToInt(NextCost))), B + FVector2f(466, 75), EFont::Black, 26, Cream, EAlign::Right, 3);
	const FString Hint = bIs ? (ARoundGame::bGoalsTakeXp ? FString::Printf(TEXT("Uses its savings, then your XP. %s to go."), *Number(FMath::Max(All - FMath::FloorToInt(T.Bar), 0))) : FString::Printf(TEXT("Uses its savings. %s to go."), *Number(FMath::Max(All - FMath::FloorToInt(T.Bar), 0))))
		: Steps > 1 ? FString::Printf(TEXT("All %d steps while you drive, for %s."), Steps, *Number(All)) : FString(TEXT("It buys this while you drive."));
	P.Text(Hint, B + FVector2f(26, 116), EFont::ExtraBold, FitPx(Hint, 452.f, 1, EFont::ExtraBold, 27.f));
	Spots.Add({ "Goal", At, { 502, 166 }, [this] { ToggleGoal(); }, true });
}

void SRoundScreens::ToggleGoal()
{
	if (!Chosen.IsValid()) return;
	const int32 Other = 1 - SubPath, Before = Chosen->Goals[Other];
	if (!Round->ToggleGoal(*Chosen, SubPath, SubTier)) { Shake("Goal"); return; }
	if (Before != Chosen->Goals[Other])
	{
		if (Fingers::Used()) GoalNotice = PathName(*Chosen->Info, Other) + (Chosen->Goals[Other] ? FString::Printf(TEXT(" now stops at step %d. Only one path goes further."), Chosen->Goals[Other]) : FString(TEXT(" no longer upgrades itself. Only one path goes further.")));
		else GoalNotice = PathName(*Chosen->Info, Other) + (Chosen->Goals[Other] ?
			FString::Printf(TEXT(" goal limited to tier %d"), Chosen->Goals[Other]) : FString(TEXT(" goal cleared")));
		GoalNoticeAt = Now;
	}
	Round->Noise2D("Click");
}

void SRoundScreens::MergeNow(ATowerActor& T, const FMergeInfo& Recipe)
{
	auto Prior = Purchases.Before(*Round, FBuildUndo::EAction::Merge, T, MergedTowers::Partner(*Round, T));
	if (!MergedTowers::Buy(*Round, T)) { Shake("Merge"); return; }
	Purchases.Done(MoveTemp(Prior));
	Offer.Reset(); bReturnQuick = false;
	if (Chosen.IsValid()) Close();
	SixAt = Now;
	SixTag = TEXT("MERGED!");
	SixPicture = MergedPicture(Recipe.Name);
	SixName = Recipe.DisplayName;
	SixWhat = Recipe.What;
}

void SRoundScreens::Buy()
{
	if (!Chosen.IsValid()) return;
	ATowerActor& T = *Chosen;
	if (T.bFree) { TakeFree(); return; }
	if (SubTier != NextTier(T, SubPath)) return;
	const int32 Path = SubPath, Tier = SubTier;
	auto Prior = Purchases.Before(*Round, FBuildUndo::EAction::Upgrade, T);
	if (!Round->PayUpgrade(T, Path)) { Shake("Buy"); return; }
	Purchases.Done(MoveTemp(Prior));
	Celebrate(T);
	if (Tier == 6)
	{
		SixAt = Now; SixTag = TEXT("TIER 6");
		const FString Base = TowerPicture(T.Info->Name, Path, 6);
		const FString Full = Base.IsEmpty() ? FString() : Base + TEXT("-full");
		SixPicture = HasPicture(Full) ? Full : Base;
		SixName = T.Info->Upgrades[Path][5].DisplayName; SixWhat = T.Info->Upgrades[Path][5].What;
	}
	if (const int32 N = NextTier(T, Path)) SubTier = N;
	Spots.Focus(SpotId(TEXT("Tier"), SubPath * 10 + SubTier));
}

void SRoundScreens::TakeFree()
{
	if (!Chosen.IsValid()) return;
	ATowerActor& T = *Chosen;
	if (SubTier != NextTier(T, SubPath)) return;
	const int32 Path = SubPath, Tier = SubTier;
	auto Prior = Purchases.Before(*Round, FBuildUndo::EAction::Upgrade, T);
	if (!Round->FreeUpgrade(T, Path)) return;
	Purchases.Done(MoveTemp(Prior));
	Celebrate(T);
	if (Tier == 6)
	{
		SixAt = Now; SixTag = TEXT("TIER 6");
		const FString Base = TowerPicture(T.Info->Name, Path, 6);
		const FString Full = Base.IsEmpty() ? FString() : Base + TEXT("-full");
		SixPicture = HasPicture(Full) ? Full : Base;
		SixName = T.Info->Upgrades[Path][5].DisplayName; SixWhat = T.Info->Upgrades[Path][5].What;
	}
	if (const int32 N = NextTier(T, Path)) SubTier = N;
	Spots.Focus(SpotId(TEXT("Tier"), SubPath * 10 + SubTier));
}

void SRoundScreens::Close()
{
	if (Now - SixAt < 60.0) { SixAt = -100; return; }
	if (Selling()) { CancelSale(); return; }
	if (bPhoneAll) { bPhoneAll = false; GoalNoticeAt = -100.; return; }
	if (bGroup) { bGroup = false; Selected.Reset(); Spots.Focus("Group"); return; }
	if (bReturnQuick && FullBoard() && bQuick) { bReturnQuick = bAllTiers = false; Spots.Focus("Details"); return; }
	bPinned = bDraggingCard = false;
	if (Chosen.IsValid()) { const int32 S = Chosen->Site - Round->Map().Sites.GetData(); Chosen = nullptr; bFollow = false; Spots.Focus(SpotId(TEXT("Tower"), S)); }
	else if (!Pick.IsNone() || Pad != INDEX_NONE || bHeld) { Pick = NAME_None; Pad = INDEX_NONE; bHeld = false; }
	else Round->SetBuilding(false);
}

void SRoundScreens::TierSix(const FPainter& P)
{
	const float T = Now - SixAt;
	const bool bIsMerge = SixTag == TEXT("MERGED!");
	P.Fill({ 0, 0 }, { W, H }, Water);
	const FVector2f C(W * .5f, H * .52f);
	for (int32 i = 0; i < 20; ++i) { const float A = FMath::DegreesToRadians(i * 18.f + (float)Now * 9.f); P.Line(TArray<FVector2f>{ C, C + FVector2f(FMath::Cos(A), FMath::Sin(A)) * 1500.f }, WaterLight, 120.f); }
	// Waves: all the cream crests first, then the water over their lower halves.
	const float Roll = -FMath::Fmod((float)Now * 58.f, 140.f);
	for (float x = Roll - 140; x < W + 140; x += 140) P.Circle({ x + 70, H - 196 }, 78, Cream);
	for (float x = Roll - 140; x < W + 140; x += 140) P.Circle({ x + 70, H - 188 }, 74, Teal);
	P.Fill({ 0, H - 200 }, { W, 200 }, Teal);
	const float Up = T > .12f ? Pop((T - .12f) / .6f) : 0.f;
	if (Up > 0.f && HasPicture(SixPicture))
	{
		const FVector2f PicBox = bIsMerge ? FVector2f(700, 700) : FVector2f(900, 790);
		const float PicBottom = bIsMerge ? H - 220.f : H - 200.f;
		P.Standing(SixPicture, { W * .5f - PicBox.X * .5f * Up, PicBottom - PicBox.Y * Up }, PicBox * Up);
	}
	float Y, An; Drop((T - .3f) / .7f, Y, An);
	if (T > .3f)
	{
		const FString TagText = SixTag.IsEmpty() ? FString(TEXT("TIER 6")) : SixTag;
		const float TagW = FMath::Max(Measure(TagText, Font(EFont::Sign, 38)).X + 68.f, 200.f);
		P.Plate(bIsMerge ? EPlate::Mustard : EPlate::Red, { W * .5f - TagW * .5f, 44 + Y }, { TagW, 78 });
		P.Text(TagText, { W * .5f, 57 + Y }, EFont::Sign, 38, bIsMerge ? Ink : Cream, EAlign::Center);
	}
	if (T > .55f)
	{
		float A2; const float Sc = Slam((T - .55f) / .4f, A2);
		const float NamePx = FMath::Min(128.f, 128.f * 1680.f / FMath::Max(Measure(SixName, Font(EFont::Sign, 128, 12)).X, 1.f));
		const FPainter G = P.Group({ W * .5f - 850, H - 340 }, { 1700, 150 }, Sc, A2);
		G.Text(SixName, { 850, 0 }, EFont::Sign, NamePx, Mustard, EAlign::Center, 12, 6);
		P.Layer = G.Layer;
	}
	if (T > .95f)
	{
		const float WhatPx = FMath::Min(38.f, 38.f * (W - 200.f) / FMath::Max(Measure(SixWhat, Font(EFont::ExtraBold, 38)).X, 1.f));
		const float WhatW = FMath::Min(Measure(SixWhat, Font(EFont::ExtraBold, WhatPx)).X + 80.f, W - 120.f);
		P.Plate(EPlate::Navy, { W * .5f - WhatW * .5f, H - 172 }, { WhatW, 82 });
		P.Text(SixWhat, { W * .5f, H - 172 + (82.f - WhatPx * 1.25f) * .5f }, EFont::ExtraBold, WhatPx, Cream, EAlign::Center);
	}
	if (T > SixWait)
	{
		// From now on any button goes on. This one is named, so nobody has to guess.
		const FKeyName K = FGameSettings::Get().Hint(EAct::Accept);
		const FString Next = TEXT("Keep building");
		const float KW = FPainter::KeyWidth(K, P.bPad), KX = W * .5f - (KW + 16.f + Measure(Next, Font(EFont::Sign, 30)).X) * .5f;
		P.Key(K, { KX, H - 74 }); P.Text(Next, { KX + KW + 16.f, H - 74 }, EFont::Sign, 30, Cream, EAlign::Left, 5);
	}
	if (T < .5f) P.Fill({ 0, 0 }, { W, H }, FLinearColor(1, 1, 1, 1.f - T * 2.f));
}

// ================================================================ pause

void SRoundScreens::Pause(FPainter& P)
{
	P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, .55f));
	P.Rope(W * .5f - 150, 40); P.Rope(W * .5f + 140, 40);
	P.Plate(EPlate::Navy, { W * .5f - 240, 40 }, { 480, 110 });
	P.Text(TEXT("TIME OUT!"), { W * .5f, 60 }, EFont::Sign, 52, Mustard, EAlign::Center);
	struct FButton { const TCHAR* Id; const TCHAR* Text; EPlate Kind; TFunction<void()> Act; };
	TArray<FButton> Buttons;
	if (Asking)
	{
		const FVector2f At(W * .5f - 380, 250);
		P.Plate(EPlate::Navy, At, { 760, 210 });
		P.Text(Asking == 1 ? TEXT("Start this round over?") : TEXT("Leave the tank alone?"), At + FVector2f(380, 32), EFont::Sign, 44, Cream, EAlign::Center);
		P.Wrapped(Asking == 1 ? TEXT("You go back to wave 1. Your towers and XP are gone.") : TEXT("This round ends here, and the game closes."), At + FVector2f(40, 108), 680, EFont::Bold, 31, Cream, 1.2f, EAlign::Center);
		Buttons = { { TEXT("Keep"), TEXT("Keep playing"), EPlate::Mustard, [this] { Asking = 0; Spots.Focus("Resume"); } },
			{ TEXT("Yes"), Asking == 1 ? TEXT("Start over") : TEXT("Leave"), EPlate::Red, [this] { const int32 What = Asking; Asking = 0; if (What == 1) Round->Restart(); else FPlatformMisc::RequestExit(false); } } };
	}
	else Buttons = { { TEXT("Resume"), TEXT("Keep driving"), EPlate::Mustard, [this] { Round->SetPaused(false); } },
		{ TEXT("Towers"), TEXT("Build towers"), EPlate::Teal, [this] { Round->SetBuilding(true); Round->SetPaused(false); } },
		{ TEXT("Again"), TEXT("Start over"), EPlate::Navy, [this] { Asking = 1; Spots.Focus("Keep"); } },
		{ TEXT("Quit"), TEXT("Leave the game"), EPlate::Navy, [this] { Asking = 2; Spots.Focus("Keep"); } } };
	float Y = Asking ? 510.f : 270.f;
	for (const FButton& B : Buttons)
	{
		const FVector2f At(W * .5f - 260, Y), Size(520, 100);
		if (Spots.Is(B.Id)) P.FocusRing(At, Size);
		P.Plate(B.Kind, At, Size);
		P.Text(B.Text, At + FVector2f(260, 27), EFont::Sign, 38, B.Kind == EPlate::Mustard ? Ink : Cream, EAlign::Center);
		Spots.Add({ B.Id, At, Size, B.Act });
		Y += 128;
	}
	if (!Spots.Get()) Spots.Focus(Asking ? "Keep" : "Resume");
	if (const FString Curse = CurseLine(Round); !Curse.IsEmpty()) P.Text(Curse, { W * .5f, 206 }, EFont::Bold, 28, Mustard, EAlign::Center, 4);
	if (!P.bPad) P.Text(TEXT("H: show the controls"), { W * .5f, H - 70 }, EFont::Bold, 26, Cream, EAlign::Center, 4);
}

// ================================================================ the end

float SRoundScreens::Line(const FPainter& P, FVector2f At, float Width, const FString& Left, const FString& Right) const
{
	P.Text(Left, At + FVector2f(0, 6), EFont::Bold, 30);
	P.Text(Right, At + FVector2f(Width, 2), EFont::Black, 36, Cream, EAlign::Right);
	for (float x = 0; x < Width; x += 9) P.Fill(At + FVector2f(x, 56), { 4, 4 }, Hex(0xFBF0D0, .3f), 2);
	return 68;
}

static FString Clock(float Seconds) { const int32 S = FMath::RoundToInt(Seconds); return FString::Printf(TEXT("%d:%02d"), S / 60, S % 60); }

void SRoundScreens::Won(FPainter& P)
{
	const float T = Now - PhaseAt - 1.6;
	float Y, An; Drop(T / .75f, Y, An);
	const FPainter S = P.Group({ W * .5f - 488, -14 + Y }, { 976, 206 }, 1, An, { .5f, -1.1f });
	S.Rope(120, 0); S.Rope(838, 0); S.Plate(EPlate::Rivets, { 0, 0 }, { 976, 206 });
	S.Text(TEXT("THE TANK LIVES!"), { 488, 24 }, EFont::Sign, 92, Mustard, EAlign::Center);
	S.Text(FString::Printf(TEXT("All %d waves sent home soaking wet"), Round->WaveCount()), { 488, 138 }, EFont::Bold, 34, Cream, EAlign::Center);
	P.Layer = S.Layer;
	const float A = EaseOut((T - .5f) / .35f);
	if (A > 0.f)
	{
		const FPainter Q = P.Faded(A); const FVector2f At(40, 232 + (1 - A) * 60);
		Q.Plate(EPlate::Navy, At, { 560, 386 });
		FVector2f L = At + FVector2f(32, 26);
		L.Y += Line(Q, L, 496, TEXT("Surfers wiped out"), Number(Round->News.Kills));
		L.Y += Line(Q, L, 496, TEXT("Water saved"), FString::Printf(TEXT("%d%%"), FMath::RoundToInt(Round->TankShare() * 100)));
		L.Y += Line(Q, L, 496, TEXT("Best trick"), Round->News.BestTrick.IsEmpty() ? TEXT("None yet") : Round->News.BestTrick);
		L.Y += Line(Q, L, 496, TEXT("Difficulty"), Round->DifficultyInfo().DisplayName);
		Q.Text(TEXT("Your time"), L + FVector2f(0, 16), EFont::Sign, 30); Q.Text(Clock(Round->News.RoundSeconds), L + FVector2f(496, 4), EFont::Black, 54, Mustard, EAlign::Right);
		P.Layer = Q.Layer;
	}
	const bool bHard = Round->DifficultyInfo().DisplayName == TEXT("Hard");
	const struct { EPlate Kind; const TCHAR* Shot; FString Title, What, Go; FKeyName K; TFunction<void()> Act; } Cards[2] = {
		{ EPlate::Red, TEXT("late"), bHard ? TEXT("Hard, once more") : TEXT("Now try Hard"), TEXT("More surfers who hit harder. Same island, same towers."), TEXT("Bring it on"), FGameSettings::Get().FirstResult(), [this] { Round->SetDifficulty("Hard"); Round->Restart(); } },
		{ EPlate::Teal, TEXT("build-clean-5"), TEXT("Play again"), TEXT("Put your towers somewhere else and see what happens."), TEXT("One more round"), HintFor(EAct::Result2), [this] { Round->Restart(); } } };
	const float Cw = (W - 80 - 32) * .5f;
	for (int32 i = 0; i < 2; ++i)
	{
		const float B = EaseOut((T - .75f - i * .13f) / .35f);
		if (B <= 0.f) continue;
		const FName Id = i ? FName("Second") : FName("First");
		const FVector2f At(40 + i * (Cw + 32), H - 40 - 300 + (1 - B) * 60), Size(Cw, 300);
		const FPainter Q = P.Faded(B);
		if (Spots.Is(Id)) Q.FocusRing(At, Size);
		Q.Plate(Cards[i].Kind, At, Size);
		Q.Fill(At + FVector2f(10, 10), { 348, 280 }, Ink, 11); Q.Image(Cards[i].Shot, At + FVector2f(14, 14), { 340, 272 });
		Q.Text(Cards[i].Title, At + FVector2f(384, 26), EFont::Sign, 42);
		Q.Wrapped(Cards[i].What, At + FVector2f(384, 88), Cw - 410, EFont::Bold, 29);
		const float KW = Q.Key(Cards[i].K, At + FVector2f(384, 226)); Q.Text(Cards[i].Go, At + FVector2f(398 + KW, 230), EFont::ExtraBold, 28);
		P.Layer = Q.Layer;
		Spots.Add({ Id, At, Size, Cards[i].Act });
	}
}

void SRoundScreens::Lost(FPainter& P)
{
	const float T = Now - PhaseAt - 1.6;
	const bool bCar = Round->LostByCar();
	P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, .42f * FMath::Min(T * 3.f, 1.f)));
	const float R = EaseOut(T / .5f);
	if (bCar)
	{
		for (int32 i = 0; i < 3; ++i) { const float A = FMath::Frac(Now / 2.4 + i / 3.); P.Circle({ 330.f + i * 170, H - 480 - A * 420 }, (70 + 25 * i) * (.4f + A * 1.3f), Hex(0x33424F, .8f * (1 - A))); }
		P.Image(TEXT("buggy"), { 60, H - 30 - 769 + (1 - R) * 60 }, { 900, 769 }, FLinearColor::White, 172);
	}
	else P.Image(TEXT("tank-3"), { -190, H + 60 - 702 + (1 - R) * 60 }, { 1420, 702 });
	float Y, An; Drop(T / .75f, Y, An);
	const FPainter S = P.Group({ W - 60 - 860, 56 + Y }, { 860, 800 }, 1, An, { .5f, -.25f });
	S.Rope(130, 0); S.Rope(712, 0); S.Plate(EPlate::Navy, { 0, 0 }, { 860, 730 });
	for (const FVector2f& O : { FVector2f(-6, 0), FVector2f(6, 0), FVector2f(0, -6), FVector2f(0, 6), FVector2f(-4, -4), FVector2f(4, 4), FVector2f(-4, 4), FVector2f(4, -4) }) S.Text(TEXT("WIPEOUT!"), FVector2f(50, 30) + O, EFont::Sign, 108, Cream);
	S.Text(TEXT("WIPEOUT!"), { 50, 30 }, EFont::Sign, 108, Red);
	float L = 168 + S.Wrapped(bCar ? FString::Printf(TEXT("Your car got wrecked on wave %d of %d."), Round->Wave(), Round->WaveCount()) : FString::Printf(TEXT("The tank burst on wave %d of %d."), Round->Wave(), Round->WaveCount()), { 50, 168 }, 760, EFont::Sign, 36) + 14;
	L += Line(S, { 50, L }, 760, TEXT("Surfers wiped out"), Number(Round->News.Kills));
	L += Line(S, { 50, L }, 760, TEXT("Waves cleared"), FString::FromInt(FMath::Max(Round->Wave() - 1, 0)));
	L += Line(S, { 50, L }, 760, TEXT("Water left"), FString::Printf(TEXT("%d%%"), FMath::RoundToInt(Round->TankShare() * 100)));
	S.Fill({ 50, L + 14 }, { 760, 116 }, Ink, 12); S.Image(bCar ? TEXT("driver-tina-torque") : TEXT("enemy-surfer"), { 66, L + 30 }, { 84, 84 });
	S.Wrapped(bCar ? TEXT("Drive through the tank's garage to fix your car. It takes a few seconds, even mid-wave.") : TEXT("When a new road opens, keep some XP for a tower there."), { 170, L + 34 }, 620, EFont::Bold, 28);
	const FVector2f Bt(50, L + 168);
	const TPair<FName, FString> Buttons[2] = { { "First", TEXT("Try again") }, { "Second", TEXT("Difficulty: ") + Round->DifficultyInfo().DisplayName } };
	for (int32 i = 0; i < 2; ++i)
	{
		const FVector2f A = Bt + FVector2f(i * 391, 0), Size(369, 92);
		if (Spots.Is(Buttons[i].Key)) S.FocusRing(A, Size);
		S.Plate(i ? EPlate::Cream : EPlate::Mustard, A, Size); S.Text(Buttons[i].Value, A + FVector2f(184, 25), EFont::Sign, i ? 26 : 30, Ink, EAlign::Center);
		Spots.Add({ Buttons[i].Key, FVector2f(W - 920, 56) + A, Size, i ? TFunction<void()>([this] { Round->NextDifficulty(); }) : TFunction<void()>([this] { Round->Restart(); }) });
	}
	P.Layer = S.Layer;
}

// ================================================================ keys

bool SRoundScreens::IsMapOpen() const { return Round && Round->IsBuilding() && !Round->IsPaused() && !FullBoard() && !(Now - SixAt < 60.0); }

void SRoundScreens::Drag(FVector2f Pixels)
{
	// The ground under the mouse stays under the mouse. The view is 50 degrees wide and faces north.
	const float PerPixel = Zoom / FMath::Max(BuildFraming::Focal(W) * Scale, 1.f);
	LookAt.X -= Pixels.X * PerPixel; LookAt.Y -= Pixels.Y * PerPixel / FMath::Sin(FMath::DegreesToRadians(MapPitch(Zoom)));
	bOverview = false;
	bFollow = false;
}

void SRoundScreens::Step(FVector2f D)
{
	if (bExtendSelection && IsMapOpen() && Chosen.IsValid() && !Selling()) { StepTower(D); return; }
	bMouse = bCentre = false; bFollow = true; Spots.Step(D);
	if (Round) Round->Noise2D("DuckHop", .6f);
}

bool SRoundScreens::HoverMap(FVector2f Point) const
{
	const bool bHit = Spots.Hover(Point);
	if (!IsMapOpen() || Selling()) return bHit;
	if (bCompare && !bExtendSelection && Chosen.IsValid() && CompareArea.bIsValid && Point.X >= CompareArea.Min.X && Point.X <= CompareArea.Max.X &&
		Point.Y >= CompareArea.Min.Y && Point.Y <= CompareArea.Max.Y)
		return bHit && !Spots.Current.ToString().StartsWith(TEXT("Tower")) && !Spots.Current.ToString().StartsWith(TEXT("Pad"));
	if (!bCompare && Chosen.IsValid() && Point.X >= W - 428.f)
		return bHit && !Spots.Current.ToString().StartsWith(TEXT("Tower")) && !Spots.Current.ToString().StartsWith(TEXT("Pad"));
	const bool bPad = bHit && Spots.Current.ToString().StartsWith(TEXT("Pad"));
	const bool bTower = bHit && Spots.Current.ToString().StartsWith(TEXT("Tower"));
	if (bHit && !bPad && !bTower) return true;
	if (bTower && !Pick.IsNone() && FBuildRules::bAnywhere) return false;
	float Best = bHit ? FVector2f::DistSquared(Point, Spots.MiddleOf(Spots.Current)) : MAX_flt;
	if (bHit) for (int32 I = 0; I < Round->Map().OwnSites; ++I)
	{
		const FName Id = SpotId(TEXT("Pad"), I);
		const FVector2f Mid = Spots.MiddleOf(Id);
		if (Mid.X < 0 || Mid.Y < 0) continue;
		const float D = FVector2f::DistSquared(Point, Mid);
		if (D < Best && (!bTower || D <= 36.f)) { Best = D; Spots.Focus(Id); }
	}
	if (Pick.IsNone() || !FBuildRules::bAnywhere)
		for (const FTowerButton& Button : TowerButtons)
		{
			// Both the face and the base count. A pad centre still wins while placing.
			const float D = FMath::Min(FVector2f::DistSquared(Point, Button.Centre), FVector2f::DistSquared(Point, Button.Foot) + 1.f);
			if (D < Best && (bTower || D <= FMath::Square(Button.Radius))) { Best = D; Spots.Focus(Button.Id); }
		}
	return Best < MAX_flt;
}

void SRoundScreens::MouseMoved(FVector2f Pixels)
{
	bMouse = true; MousePx = Pixels;
	const FName Was = Spots.Current;
	bOver = HoverMap(ToSheet(Pixels));
	if (bOver && Was != Spots.Current && Round) Round->Noise2D("DuckHop", .5f);
}

FVector2f SRoundScreens::PickPoint(FVector2f Pixels) const { return (Pixels / FMath::Max(Owner->ViewScale(), .01f) - PickAt) / PickFit; }

void SRoundScreens::PickFinger(ETouchType::Type Type, FVector2f Pixels)
{
	if (!Owner.IsValid()) return;
	FWorldOff::Busy(1.5);
	FPhoneHeat::Busy(1.5);
	bMouse = true; MousePx = Pixels;
	if (Type == ETouchType::Began) { PickTouched = Pixels; bPickMoved = false; Spots.Hover(PickPoint(Pixels)); return; }
	if (FVector2f::Distance(Pixels, PickTouched) > 30.f * Owner->ViewScale()) bPickMoved = true;
	if (Type != ETouchType::Ended) return;
	if (!bPickMoved) { if (Spots.Hover(PickPoint(Pixels))) Fingers::Tick(); Click(); }
}

void SRoundScreens::Click()
{
	if (Round && Round->IsPicking())
	{
		if (Loot.IsChoosing())
		{
			// What is under the pointer now, not what was there when it last moved: the click before may have hung up something else.
			if (!Owner.IsValid()) return;
			FVector2f Point = MousePx;
			if (!bMouse)
			{
				double X, Y;
				if (!Owner->GetMousePosition(X, Y)) return;
				Point = FVector2f(float(X), float(Y));
			}
			if (!Spots.Hover(PickPoint(Point))) return;
		}
		Loot.Act(*Round, Spots);
		return;
	}
	if (Now - SixAt < 60.0) { if (SixTag == TEXT("MERGED!") || Now - SixAt > SixWait) SixAt = -100; return; }
	if (Selling())
	{
		if (bMouse && !Spots.Hover(ToSheet(MousePx))) return;
		Spots.Act();
		return;
	}
	// The map may have glided under a stationary pointer since the last mouse move.
	if (bMouse && IsMapOpen()) bOver = HoverMap(ToSheet(MousePx));
	if (bPhoneAll && bMouse && !bOver) { Close(); return; }
	// With a tower in the hand only the tick builds. The cross, another card and "Close" are buttons like all others.
	if (bPlaced && Placing()) { if (bOver) Spots.Act(); return; }
	if (OnGround()) { ChooseGround(); return; }
	// Another place, while the card still waits for the last one
	if (bMouse && !bOver && IsMapOpen() && Chosen.IsValid() && Owner.IsValid())
	{
		const FVector2f Point = ToSheet(MousePx);
		if (bCompare && CompareArea.bIsValid && Point.X >= CompareArea.Min.X && Point.X <= CompareArea.Max.X && Point.Y >= CompareArea.Min.Y && Point.Y <= CompareArea.Max.Y) return;
		if (Point.X < RackWidth()) Close();
		return;
	}
	if (bMouse && !bOver && IsMapOpen() && FBuildRules::bAnywhere && FBuildRules::Knows(*Round)) { bHeld = false; Pad = INDEX_NONE; ChooseGround(); return; }
	// A click beside everything does nothing, wherever the duck sits.
	if (bMouse && !bOver) return;
	Spots.Act();
}

bool SRoundScreens::Press(const FKey& K)
{
	if (!Round) return false;
	if (K.IsGamepadKey()) bMouse = false;
	if (Round->IsPicking()) return Loot.Press(K, *Round, Spots);
	if (K == EKeys::Gamepad_Special_Left && Round->IsBuilding()) bViewHeld = true;
	if (Round->IsBuilding() && !Round->IsPaused() && !Selling() && Purchases.Available() &&
		(K == EKeys::Z || (bViewHeld && K == EKeys::Gamepad_FaceButton_Left))) { UndoBuild(); return true; }
	if (Now - SixAt < 60.0) { if ((SixTag == TEXT("MERGED!") && (K == EKeys::Enter || K == EKeys::Gamepad_FaceButton_Bottom)) || Now - SixAt > SixWait) SixAt = -100; return true; }
	if (bCompare && IsMapOpen() && !Selling() && !bGroup)
	{
		if (bAttention && (K == EKeys::Tab || (bViewHeld && K == EKeys::Gamepad_FaceButton_Top)))
		{
			bExtendSelection = false;
			NextAlert(); return true;
		}
		if (bPairLines && Offer.IsValid() && (K == EKeys::M || (bViewHeld && K == EKeys::Gamepad_RightShoulder)))
		{
			bExtendSelection = false;
			if (Chosen.IsValid() && Offer != Chosen) return true;
			ATowerActor* Mate = nullptr; FMergeInfo Recipe;
			if (MergedTowers::Offered(*Round, *Offer, Mate, Recipe)) MergeNow(*Offer, Recipe);
			return true;
		}
	}
	// Nothing left to undo or to merge. On their own these buttons set goals, buy and drive on, and nobody who holds View means that.
	if (bViewHeld && IsMapOpen() && !Selling() && !bGroup && (K == EKeys::Gamepad_FaceButton_Left || K == EKeys::Gamepad_FaceButton_Top || K == EKeys::Gamepad_RightShoulder)) { Round->Noise2D("Click"); return true; }
	if (bCompare && IsMapOpen() && !Selling() && (K == EKeys::LeftShift || K == EKeys::RightShift || K == EKeys::Gamepad_Special_Left))
	{
		bExtendSelection = true;
		return true;
	}
	if (bCompare && bExtendSelection && !Selling() && IsMapOpen() && (K == EKeys::Enter || K == EKeys::Gamepad_FaceButton_Bottom))
	{
		const FString Id = Spots.Current.ToString();
		if (Id.StartsWith(TEXT("Tower")))
		{
			const int32 Site = FCString::Atoi(*Id.Mid(5));
			if (Round->Map().Sites.IsValidIndex(Site)) if (ATowerActor* T = Round->TowerAt(Site)) MultiSelect(*T);
			return true;
		}
	}
	if (Round->IsBuilding() && !Round->IsPaused() && Chosen.IsValid())
	{
		const bool bSell = K == EKeys::Delete || K == EKeys::Gamepad_RightThumbstick;
		if (Selling())
		{
			if (bSell) ConfirmSale();
			else if (K == EKeys::Escape || K == EKeys::Gamepad_FaceButton_Right || K == EKeys::RightMouseButton) CancelSale();
			else if (K == EKeys::Enter || K == EKeys::Gamepad_FaceButton_Bottom) Spots.Act();
			return true;
		}
		if (bSell) { AskSale(); return true; }
		if (K == EKeys::P || K == EKeys::Gamepad_LeftThumbstick) { SwitchGoalWallet(); return true; }
	}
	if (K == EKeys::Enter || K == EKeys::Gamepad_FaceButton_Bottom) { if (OnGround()) ChooseGround(); else Spots.Act(); return true; }
	if (Round->IsPaused())
	{
		if (K == EKeys::Escape || K == EKeys::Gamepad_FaceButton_Right || K == EKeys::Gamepad_Special_Right) { if (Asking) { Asking = 0; Spots.Focus("Resume"); } else Round->SetPaused(false); return true; }
		return false;
	}
	if (Round->IsBuilding())
	{
		const bool bGoalKey = K == EKeys::G || K == EKeys::Gamepad_FaceButton_Left;
		if (K == EKeys::RightMouseButton && bMouse && Owner.IsValid())
			bOver = HoverMap(ToSheet(MousePx));
		const FString Focused = Spots.Current.ToString();
		if (IsMapOpen() && bGroupGoals && bQuick && Focused.StartsWith(TEXT("Card")) &&
			((K == EKeys::RightMouseButton && bOver) || (bGoalKey && Pick.IsNone())))
		{
			BeginGroup(FName(*Focused.Mid(4)));
			return true;
		}
		if (IsMapOpen() && bRepeat && !Pick.IsNone() && K == EKeys::Gamepad_FaceButton_Left)
		{
			bPinned = !bPinned;
			Round->Noise2D("Click");
			return true;
		}
		if (Chosen.IsValid())
		{
			if (K == EKeys::Q || K == EKeys::E || K == EKeys::Gamepad_LeftShoulder || K == EKeys::Gamepad_RightShoulder)
			{
				BuyNext(K == EKeys::Q || K == EKeys::Gamepad_LeftShoulder ? 0 : 1);
				return true;
			}
			if (!bCompare && IsMapOpen() && !bGroup && K == EKeys::I)
			{
				bAllTiers = bReturnQuick = true; Spots.Focus(SpotId(TEXT("Tier"), SubPath * 10 + SubTier));
				return true;
			}
			// The right mouse button is about what lies under it. Beside the upgrades it still goes back.
			const FString On = Focused;
			const bool bUpgrade = On.StartsWith(TEXT("Tier")) || On == TEXT("Buy") || On == TEXT("Goal") || On == TEXT("Free") || On == TEXT("QuickA") || On == TEXT("QuickB");
			if (K == EKeys::RightMouseButton ? bOver && bUpgrade : K == EKeys::G || K == EKeys::Gamepad_FaceButton_Left)
			{
				if (bGroup)
				{
					if (On.StartsWith(TEXT("Tier")))
					{
						const int32 Tile = FCString::Atoi(*On.Mid(4));
						ChooseTier(Tile / 10, Tile % 10);
					}
					return true;
				}
				if (On == TEXT("QuickA") || On == TEXT("QuickB"))
				{
					SubPath = On == TEXT("QuickA") ? 0 : 1; SubTier = Chosen->Tier[SubPath] + 1;
				}
				if (On.StartsWith(TEXT("Tier")))
				{
					const int32 Tile = FCString::Atoi(*On.Mid(4));
					SubPath = Tile / 10; SubTier = Tile % 10;
				}
				ToggleGoal();
				return true;
			}
		}
		if (K == EKeys::Escape || K == EKeys::Gamepad_FaceButton_Right || K == EKeys::RightMouseButton) { Close(); return true; }
		if (!FGameSettings::IsPageKey(K) && FGameSettings::Get().Uses(EAct::Build, K)) { Round->SetBuilding(false); return true; }
		// With up to eight kinds, the cards have number keys in the order you picked them, and the shoulder buttons walk through them.
		static const FKey Digits[10] = { EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Five, EKeys::Six, EKeys::Seven, EKeys::Eight, EKeys::Nine, EKeys::Zero };
		static const FKey NumPad[10] = { EKeys::NumPadOne, EKeys::NumPadTwo, EKeys::NumPadThree, EKeys::NumPadFour, EKeys::NumPadFive, EKeys::NumPadSix, EKeys::NumPadSeven, EKeys::NumPadEight, EKeys::NumPadNine, EKeys::NumPadZero };
		for (int32 i = 0; i < 10; ++i) if (K == Digits[i] || K == NumPad[i]) { if (IsMapOpen()) { RepeatKey = K; bRepeated = false; GrabCard(i); return true; } return false; }
		if (K == EKeys::Gamepad_LeftShoulder || K == EKeys::Gamepad_RightShoulder) { StepCard(K == EKeys::Gamepad_RightShoulder ? 1 : -1); return true; }
		return false;
	}
	const auto Go = [&](FName Id) { Spots.Focus(Id); Spots.Act(); return true; };
	if (K == EKeys::One) return Go("First");
	if (K == EKeys::Two || K == EKeys::Gamepad_FaceButton_Left) return Go("Second");
	return false;
}

void SRoundScreens::Finger(ETouchType::Type Type, FVector2f Pixels)
{
	if (!Owner.IsValid()) return;
	if (Round && Round->IsPicking()) { PickFinger(Type, Pixels); return; }
	if (Type == ETouchType::Began) { FingerFrom = Pixels; bFingerMoved = false; }
	int32 X = 0, Y = 0; Owner->GetViewportSize(X, Y);
	bFingerMoved |= FVector2f::Distance(Pixels, FingerFrom) > Y * .02f;
	MouseMoved(Pixels);
	if (Type == ETouchType::Ended && !bFingerMoved) Click();
}
