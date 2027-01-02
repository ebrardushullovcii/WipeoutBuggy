// The build camera draws the same three-quarter, tier-specific figures as the cards.
// Their centres are screen targets only. Building, merging and range always use the actual feet.
#include "RoundScreens.h"
#include "Fingers.h"
#include "ClamAct.h"
#include "Endless.h"
#include "GameData.h"
#include "GameSettings.h"
#include "MergedTowers.h"
#include "Profile.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TowerActor.h"
#include "TowerSquares.h"

using namespace Sign;

namespace
{
	void Base(const FPainter& P, FVector2f At, float Radius, const FLinearColor& Rim)
	{
		TArray<FVector2f> Edge;
		for (int32 I = 0; I <= 24; ++I)
		{
			const float A = I * PI / 12.f;
			Edge.Add(At + FVector2f(FMath::Cos(A), FMath::Sin(A) * .4f) * Radius);
		}
		P.Shape(Edge, Navy); P.Line(Edge, Ink, 7); P.Line(Edge, Rim, 3);
	}

	struct FFigureBounds
	{
		const TCHAR* Name;
		FVector2f Start, Size;
		TArray<FVector2f> Outline;
	};

	const FFigureBounds* BoundsOf(const FString& Picture)
	{
		static const FFigureBounds Figures[] = {
#include "BuildFigureBounds.inl"
		};
		static const TMap<FString, const FFigureBounds*> ByName = []
		{
			TMap<FString, const FFigureBounds*> Result;
			for (const auto& F : Figures) Result.Add(F.Name, &F);
			return Result;
		}();
		return ByName.FindRef(Picture);
	}

	void Figure(const FPainter& P, const FString& Picture, FVector2f Foot, FVector2f Size, const FLinearColor& Edge, bool bLit)
	{
		if (Picture.IsEmpty()) return;
		const FFigureBounds* Shape = BoundsOf(Picture);
		const FVector2f Native = PictureSize(Picture), Box = Shape ? Shape->Size : Native;
		const float Scale = FMath::Min(Size.X / Box.X, Size.Y / Box.Y);
		const FVector2f At = Foot - FVector2f(Box.X * .5f, Box.Y) * Scale - (Shape ? Shape->Start * Scale : FVector2f::ZeroVector);
		if (bLit && Shape && Shape->Outline.Num() > 2)
		{
			TArray<FVector2f> Contour;
			for (const FVector2f& Point : Shape->Outline) Contour.Add(At + Point * Scale);
			Contour.Add(At + Shape->Outline[0] * Scale);
			P.Line(Contour, Ink, 13.f);
			P.Line(Contour, Edge, 9.f);
		}
		else
		{
			for (const FVector2f Offset : { FVector2f(-2, 0), FVector2f(2, 0), FVector2f(0, -2), FVector2f(0, 3) })
				P.Image(Picture, At + Offset, Native * Scale, FLinearColor::Black);
		}
		P.Image(Picture, At, Native * Scale);
	}

}

ATowerActor* SRoundScreens::BuildGhost() const { return Ghost.Get(); }

void SRoundScreens::Figures(FPainter& P)
{
	TowerButtons.Reset();
	struct FFootSign { int32 Index, Kind, Level; FVector2f Foot; bool bBright, bBroken, bSelect, bMerged; };
	TArray<FFootSign, TInlineAllocator<48>> Marks;
	const float CloseUp = FMath::Clamp((MaxZoom / FMath::Max(Zoom, 1.f) - 1.f) * .65f, 0.f, 1.f);
	const float High = FigureHeight * (1.f + .73f * CloseUp);
	const bool bPlace = !Pick.IsNone() && FBuildRules::bAnywhere;
	struct FStanding
	{
		ATowerActor* Part;
		const ATowerActor* Whole;
		FName Id;
		float Depth;
		int32 Layer;
	};
	TArray<FStanding, TInlineAllocator<48>> Visible;
	TSet<const ATowerActor*> Merged;
	for (ATowerActor* T : Round->AllTowers())
	{
		if (!T || !T->Site || MergedTowers::IsMerged(*T)) continue;
		const ATowerActor* Whole = MergedTowers::Whole(*Round, *T);
		if (Whole && Merged.Contains(Whole)) continue;
		if (Whole) Merged.Add(Whole);
		const FName Id(*FString::Printf(TEXT("Tower%d"), int32(T->Site - Round->Map().Sites.GetData())));
		const bool Hover = Spots.Is(Id) && (!bMouse || bOver) && !OnGround() && !bPlace;
		Visible.Add({ T, Whole, Id, float((Whole ? Whole : T)->GetActorLocation().Y), Hover ? 2 : Chosen.Get() == T && !bGroup ? 1 : 0 });
	}
	// North is up. Lift the hovered figure through its neighbours in paint order only.
	Visible.Sort([](const FStanding& A, const FStanding& B)
	{
		if (A.Layer != B.Layer) return A.Layer < B.Layer;
		if (A.Depth != B.Depth) return A.Depth < B.Depth;
		return A.Part->Index < B.Part->Index;
	});
	for (const FStanding& Entry : Visible)
	{
		ATowerActor* T = Entry.Part;
		const ATowerActor* Whole = Entry.Whole;
		const ATowerActor& Show = Whole ? *Whole : *T;
		const FName Id = Entry.Id;
		const FVector World = Show.GetActorLocation();
		const FVector2f Virtual((World.X - LookAt.X) * .11f + W * .5f, (World.Y - LookAt.Y) * .11f + H * .45f);
		const auto Open = [this, T] { if (!MultiSelect(*T)) PickTower(*T); };
		FVector2f Foot;
		if (!Project(World, Foot) || Foot.X < 0 || Foot.X > W || Foot.Y < 0 || Foot.Y > H)
		{
			if (!bPlace) Spots.Add({ Id, { -900, -900 }, { 1, 1 }, Open, true, Virtual });
			continue;
		}
		const bool bOn = Spots.Is(Id) && (!bMouse || bOver) && !OnGround() && !bPlace;
		const bool bTeam = !Whole && InGroup(*T);
		const bool bRole = bCompare && !Whole && TowerSigns::Matches(*T, HoverRole);
		const bool bLit = bOn || (T == Chosen.Get() && !bGroup) || bTeam || bRole;
		if (bCompare && bOn && !Chosen.IsValid() && !bHeld) HoverRange(P, Show);
		const FLinearColor Rim = bRole ? TowerSigns::Color(HoverRole) : bTeam ? Purple : bLit ? Mustard : Show.IsBroken() ? Red : Cream;
		const FString Picture = TowerPicture(Show);
		const FFigureBounds* Bounds = BoundsOf(Picture);
		const FVector2f Native = Bounds ? Bounds->Size : FVector2f(1, 1);
		// Shrink close neighbours at island scale. Their spacing in the world, not
		// the screen edges or anything moving past, determines the size.
		float Distance = 3500.f;
		for (const FStanding& Other : Visible) if (Other.Part != T)
		{
			const FVector There = (Other.Whole ? Other.Whole : Other.Part)->GetActorLocation();
			Distance = FMath::Min(Distance, float(FVector::Dist2D(World, There)));
		}
		const float Tight = FMath::Clamp((3500.f - Distance) / 1900.f, 0.f, 1.f);
		const int32 Level = bCompare ? FMath::Max(Show.Tier[0], Show.Tier[1]) : T->Tier[0] + T->Tier[1];
		const float Growth = bCompare && bGrowFigures ? .81f + .042f * Level : 1.f - Tight * (1.f - NeighbourSize * .01f) * (1.f - CloseUp);
		const float Age = float(Now - CelebrateAt);
		const bool Pulse = bCompare && bBuyPulse && !FGameSettings::Live.bCalm && Celebrated.Get() == T && Age >= 0 && Age < .46f;
		const float Bounce = Pulse ? 1.f + .12f * FMath::Sin(Age / .46f * PI) : 1.f;
		// Merges use one wide illustration for two sites. Let the full silhouette fill that space.
		const bool Special = Whole && bCompare && bGrowFigures;
		const float Height = bFigures ? High * (Special ? 1.44f : Growth) * Bounce : 34.f;
		const float Width = bFigures ? FMath::Clamp(Height * Native.X / FMath::Max(Native.Y, 1.f), Height * .48f, Height * (Special ? 1.65f : .93f)) : 36.f;
		const FVector2f Size(Width, Height);
		const float Rad = FMath::Clamp(Width * .45f, 16.f, 38.f);
		const FVector2f Half(Width * .5f + 5.f, Height * .5f + 4.f);
		const FVector2f BaseAt = Foot;
		const FVector2f Body = BaseAt - FVector2f(0, Height * .5f - 6.f);
		if (bFigures)
		{
			if (bTestFeet)
			{
				FVector2D Actual;
				if (Owner->ProjectWorldLocationToScreen(World, Actual))
				{
					TestFootError = FMath::Max(TestFootError, FVector2f::Distance(BaseAt, FVector2f(Actual) / Owner->ViewScale()));
					++TestFootSamples;
				}
			}
			if (Pulse)
			{
				const FVector2f Centre = BaseAt - FVector2f(0, Height * .5f);
				for (int32 I = 0; I < 8; ++I)
				{
					const float Angle = I * PI * .25f;
					P.Star(Centre + FVector2f(FMath::Sin(Angle), FMath::Cos(Angle)) * (Height * (.32f + Age)), 10.f * (1.f - Age / .46f), Mustard);
				}
			}
			if (bCompare && T == Chosen.Get() && !bGroup)
			{
				P.Circle(Body, Height * .58f, Mustard.CopyWithNewOpacity(.36f), 7.f, Ink);
				P.Circle(Body, Height * .58f, Ink.CopyWithNewOpacity(0.f), 4.f, Mustard);
			}
			const FPainter Layer = P.Faded(HoverRole == INDEX_NONE || bRole ? 1.f : .16f);
			Base(Layer, BaseAt, Rad, Rim);
			Figure(Layer, Picture, BaseAt, Size, Rim, bLit);
			P.Layer = Layer.Layer;
		}
		const float K = TagScale * .009f * FMath::Clamp(Height / 85.f, .79f, 1.f);
		const FVector2f Badge = BaseAt + FVector2f(Rad * .77f, 2);
		const int32 Main = TowerSigns::Main(*T);
		if (bCompare && bPurpose)
			Marks.Add({ T->Index, TowerSigns::Path(*T->Info, Main), Level, BaseAt, HoverRole == INDEX_NONE || bRole, Show.IsBroken(), T == Chosen.Get() && !bGroup, Whole != nullptr });
		else
		{
			P.Circle(Badge, 15.f * K, Show.IsBroken() ? Red : Navy, 2.f * K, Rim);
			P.Text(Show.IsBroken() ? TEXT("!") : FString::FromInt(Level), Badge - FVector2f(0, 13) * K, EFont::Black, 21.f * K, Cream, EAlign::Center);
		}
		const float Cost = T->bSaves && !Whole ? T->BarSize() : 0.f;
		if (Cost > 0 && T->Bar > 0)
			P.Bar(BaseAt + FVector2f(-Rad, 6), { Rad * 1.35f, 6 }, FMath::Clamp(T->Bar / Cost, 0.f, 1.f), Hex(0xC79AFF), 3.f, false);
		if (Show.Health < Show.MaxHealth && !Show.IsBroken())
			P.Bar(BaseAt + FVector2f(-Rad, 13), { Rad * 1.35f, 6 }, Show.Health / FMath::Max(Show.MaxHealth, 1.f), Red, 3.f, false);
		if ((!bCompare && T->HasGoal() && bGoalFlags && !Whole) || bTeam)
		{
			const FVector2f Flag = BaseAt - FVector2f(Rad + 6, 17);
			P.Outlined(Flag - FVector2f(2, 2), { 6, 25 }, Cream, 2, 1);
			const TArray<FVector2f> Pennant{ Flag, Flag + FVector2f(24, 0), Flag + FVector2f(19, 8), Flag + FVector2f(24, 16), Flag + FVector2f(0, 16), Flag };
			P.Shape(Pennant, Purple); P.Line(Pennant, Ink, 2);
			if (!bCompare) for (int32 Path : { 0, 1 })
			{
				const int32 Goal = bTeam && GroupGoals[Path] ? GroupGoals[Path] : T->Goals[Path];
				if (!Goal || Goal <= T->Tier[Path]) continue;
				const FVector2f BadgeAt = Flag + FVector2f(10, Path == 0 ? -3.f : 16.f);
				P.Circle(BadgeAt, 10.f, PathColor(T->Info->Name, Path), 2.f, Purple);
				P.Text(FString::FromInt(Goal), BadgeAt - FVector2f(0, 10), EFont::Black, 16, Cream, EAlign::Center, 1);
			}
		}
		ATowerActor* Other = nullptr; FMergeInfo Merge;
		const bool bMerge = MergedTowers::Offered(*Round, *T, Other, Merge);
		if (bCompare && bAttention && !bTeam && !Whole && !bPlace)
		{
			const FVector2f Mark = BaseAt - FVector2f(0, Height + 10);
			if (T->IsBroken()) { P.Circle(Mark, 16, Red, 3, Ink); P.Text(TEXT("!"), Mark - FVector2f(0, 15), EFont::Black, 23, Cream, EAlign::Center); }
			else if (bMerge) P.Star(Mark, 17, Mustard);
			else if (T->bFree || T->IsReady()) P.Star(Mark, 15, Hex(0xCFABFF));
			else if (Sleeping(*T)) P.Text(TEXT("Zzz"), Mark - FVector2f(0, 19), EFont::Black, 26, Cream, EAlign::Center, 4);
			else if (bGoalFlags && T->HasGoal()) { if (Fingers::Used()) P.Star(Mark, 17, Cream); P.Star(Mark, Fingers::Used() ? 13 : 11, Purple); }
		}
		else if (!bCompare && ((T->bFree && !Whole) || bMerge)) P.Star(BaseAt - FVector2f(Rad, 32), 13, bMerge ? Mustard : Hex(0xBA91FF));
		if (bOn && !bHeld)
		{
			FString State = T->bTowed ? TEXT("On the hook") : Show.IsBroken() ? TEXT("Repair") : bMerge ? TEXT("Merge") :
				T->bFree && !Whole ? TEXT("Free upgrade") : FString::Printf(TEXT("Tiers %d + %d"), T->Tier[0], T->Tier[1]);
			if (!Whole) for (int32 Path : { 0, 1 }) if (T->Goals[Path])
				State += FString::Printf(TEXT("   /   Goal %d: %s"), T->Goals[Path], *T->Info->Upgrades[Path][T->Goals[Path] - 1].DisplayName);
			if (Cost > 0) State += FString::Printf(TEXT("   /   %d of %d XP saved"), FMath::FloorToInt(T->Bar), FMath::RoundToInt(Cost));
			TowerDetail = bCompare ? Show.Info->DisplayName : Show.Info->DisplayName + TEXT("   /   ") + State;
			if (bCompare && bPurpose && !Whole) TowerDetail += FString::Printf(TEXT("   /   %s %d"), TowerSigns::Name(TowerSigns::Path(*T->Info, Main)), Level);
			for (int32 Gives = 0; Gives < TowerSquares::Kinds; ++Gives) if (TowerSquares::Has(*T, Gives)) TowerDetail += TEXT("   /   ") + TowerSquares::Says(Gives, T->Info->Name);
			if (bCompare && bBuildHelp && bAttention && !Whole && !bMerge && !T->IsReady() && Sleeping(*T))
			{
				TowerDetail += TEXT("   /   0 XP last wave");
				if (UProfile* Me = UProfile::Get(Round); Me && !Me->KnowsBuild(UProfile::EBuildLesson::Idle))
				{
					TabHintAt = Now; Me->LearnedBuild(UProfile::EBuildLesson::Idle);
				}
				if (Now - TabHintAt < 4.) TowerDetail += TEXT("   /   ") + FGameSettings::Get().Shortcut(EAct::Attention,P.bPad) + TEXT(" for next");
			}
			if (!bDetailsBelow) SpotSays = { TowerDetail, Body, true, 0.f };
		}
		TagBoxes.Add(FBox2f(Body - Half, Body + Half));
		TowerButtons.Add({ Id, Body, HitRadius, BaseAt });
		if (!bPlace) Spots.Add({ Id, Body - Half, Half * 2.f, Open, true, Virtual });
	}
	// Foot signs come last and use stable tower order. A hover changes paint order only.
	Marks.Sort([](const FFootSign& A, const FFootSign& B) { return A.Index < B.Index; });
	TArray<FBox2f> Occupied;
	const float ScaleOfMark = TagScale * .0085f;
	for (const FFootSign& Mark : Marks)
	{
		const FVector2f HalfSign = FVector2f(Mark.bMerged ? 47.f : 27.f, 18) * ScaleOfMark;
		const FVector2f Want = Mark.Foot + FVector2f(0, 17) * ScaleOfMark;
		FVector2f At = Want;
		const FBox2f Room(FVector2f(HalfSign.X, FMath::Clamp(Mark.Foot.Y + HalfSign.Y - 3.f, HalfSign.Y, MapBottom() - HalfSign.Y)),
			FVector2f(W, MapBottom()) - HalfSign);
		if (!SignRoom::Nearest(Want, Room, Occupied, At)) At = Want;
		if (Mark.Foot.Y > MapBottom() + 18.f) continue;
		Occupied.Add(FBox2f(At - HalfSign * 2.f, At + HalfSign * 2.f));
		const FPainter Layer = P.Faded(Mark.bBright ? 1.f : .17f);
		if (FVector2f::Distance(At, Want) > 16.f) Layer.Line(TArray<FVector2f>{ Mark.Foot, At }, Ink, 4);
		const FLinearColor C = Mark.bBroken ? Red : Mark.bMerged ? Mustard : TowerSigns::Color(Mark.Kind);
		Layer.Outlined(At - HalfSign, HalfSign * 2.f, C, 17.f * ScaleOfMark, 3.f, Mark.bSelect ? Mustard : Ink);
		if (Mark.bMerged)
		{
			Layer.Star(At - FVector2f(30, 0) * ScaleOfMark, 11.f * ScaleOfMark, Cream);
			Layer.Text(Mark.bBroken ? TEXT("Repair") : TEXT("Merged"), At + FVector2f(10, -10) * ScaleOfMark, EFont::Black, 16.f * ScaleOfMark, Ink, EAlign::Center);
		}
		else
		{
			TowerSigns::Draw(Layer, Mark.Kind, At - FVector2f(9, 0) * ScaleOfMark, 17.f * ScaleOfMark, false);
			Layer.Text(Mark.bBroken ? TEXT("!") : Number(Mark.Level), At + FVector2f(13, -15) * ScaleOfMark, EFont::Black, 23.f * ScaleOfMark, Cream, EAlign::Center, 2);
		}
		P.Layer = Layer.Layer;
		TagBoxes.Add(FBox2f(At - HalfSign, At + HalfSign));
	}
	if (bFigures && !Pick.IsNone() && Ghost.IsValid() && (OnGround() || Spots.Current.ToString().StartsWith(TEXT("Pad"))))
	{
		FVector2f Foot;
		if (Project(Ghost->GetActorLocation(), Foot))
		{
			const bool Allowed = OnGround() ? Aim.bOk && bGhostOk : Round->CanBuild(GhostSite, Pick);
			FPainter Preview = P.Faded(.74f);
			Figure(Preview, TowerPicture(Pick, 0, 0), Foot, { High, High }, Allowed ? Green : Red, true);
			P.Layer = Preview.Layer;
			P.Piece(Allowed ? TEXT("check") : TEXT("cross"), Foot + FVector2f(12, -36), { 37, 37 });
		}
	}
}

FName SRoundScreens::CardUnderMouse() const
{
	if (!bDragCards || !bMouse || !bOver || !IsMapOpen() || Selling()) return NAME_None;
	const FString On = Spots.Current.ToString();
	return On.StartsWith(TEXT("Card")) ? FName(*On.Mid(4)) : NAME_None;
}

bool SRoundScreens::DragCard(FName Type, FVector2f Pixels)
{
	if (!bDragCards || !IsMapOpen() || !Round->TowerKinds().Contains(Type)) return false;
	const FTowerInfo* Info = FGameData::Get().Tower(Type);
	if (!Info || FClam::Purse(*Round) < Info->BuildXp) { Shake("Wallet"); return false; }
	Chosen = nullptr; bHeld = bGroup = bPinned = false; Pad = INDEX_NONE;
	Pick = Type; bDraggingCard = true;
	MouseMoved(Pixels);
	return true;
}

void SRoundScreens::DropCard(FVector2f Pixels)
{
	if (!bDraggingCard || !IsMapOpen() || Pick.IsNone()) return;
	MouseMoved(Pixels);
	bDraggingCard = false;
	if (bOver && Spots.Current.ToString().StartsWith(TEXT("Pad"))) Spots.Act();
	else if (!bOver && OnGround() && ToSheet(Pixels).Y < MapBottom()) ChooseGround();
	else Pick = NAME_None;
}

void SRoundScreens::Released(const FKey& Key)
{
	if (Key == EKeys::LeftShift || Key == EKeys::RightShift || Key == EKeys::Gamepad_Special_Left)
	{
		bExtendSelection = false;
		if (Key == EKeys::Gamepad_Special_Left) bViewHeld = false;
		if (bGroup && !bMouse) Spots.Focus("Tier1");
	}
	if (RepeatKey != Key) return;
	RepeatKey = FKey();
	if (bRepeated && !bPinned) Pick = NAME_None;
	bRepeated = false;
}

void SRoundScreens::AfterBuild(ATowerActor* T)
{
	// On a phone every new tower can start with an auto-upgrade, picked on the page for many at once.
	if (const int32 Steps = T && Fingers::Has() ? FGameSettings::Get().Num("autonew") : 0)
	{
		const int32 Side = AEndless::SideTiers(Round, FMath::RoundToInt(Round->Rule("OffPathTiers")));
		int32 Want[2] = { Steps / 10, Steps % 10 };
		// Saved from Endless with both paths past 2: keep the top path primary instead of letting bottom overwrite top.
		if (Want[0] > Side && Want[1] > Side) Want[1] = Side;
		for (int32 Path : { 0, 1 }) if (Want[Path] && T->Goals[Path] != Want[Path]) Round->ToggleGoal(*T, Path, Want[Path]);
	}
	if (UProfile* Me = UProfile::Get(Round)) Me->LearnedBuild(UProfile::EBuildLesson::Place);
	Purchases.Placed(*Round, *T);
	Celebrate(*T);
	bHeld = false; Pad = INDEX_NONE;
	const bool Repeat = bRepeat && (bPinned || RepeatKey.IsValid() || bExtendSelection || (Owner.IsValid() &&
		(Owner->IsInputKeyDown(FGameSettings::Get().KeyOf(EAct::Group,false)) || Owner->IsInputKeyDown(EKeys::RightShift))));
	Pick = Repeat && FClam::Purse(*Round) >= T->Info->BuildXp ? T->Info->Name : NAME_None;
	bRepeated = !Pick.IsNone() && RepeatKey.IsValid();
	if (Pick.IsNone()) bPinned = false;
	Spots.Focus(FName(*FString::Printf(TEXT("Tower%d"), int32(T->Site - Round->Map().Sites.GetData()))));
}

void SRoundScreens::StepTower(FVector2f Direction)
{
	if (!IsMapOpen() || !Chosen.IsValid() || (bGroup && !bExtendSelection) || Selling()) { Step(Direction); return; }
	// The stick changes tower, D-pad explores its controls. Never buy on a stick movement.
	bMouse = bCentre = false;
	const ATowerActor* From = Chosen.Get();
	if (bExtendSelection && Spots.Current.ToString().StartsWith(TEXT("Tower")))
	{
		const int32 Site = FCString::Atoi(*Spots.Current.ToString().Mid(5));
		if (Round->Map().Sites.IsValidIndex(Site)) if (ATowerActor* Focus = Round->TowerAt(Site)) From = Focus;
	}
	const FVector Start = From->GetActorLocation();
	const FVector2f Across(-Direction.Y, Direction.X);
	ATowerActor* Best = nullptr;
	float Score = MAX_flt;
	for (ATowerActor* T : Round->AllTowers())
	{
		if (!T || T == From || MergedTowers::IsMerged(*T)) continue;
		const FVector Diff = T->GetActorLocation() - Start;
		const FVector2f D(Diff.X, Diff.Y);
		const float Along = D | Direction, Cost = Along + 2.6f * FMath::Abs(D | Across);
		if (Along > 1.f && Cost < Score) { Best = T; Score = Cost; }
	}
	if (Best)
	{
		if (bExtendSelection) Spots.Focus(FName(*FString::Printf(TEXT("Tower%d"), int32(Best->Site - Round->Map().Sites.GetData()))));
		else PickTower(*Best);
		Round->Noise2D("DuckHop", .6f);
	}
}


void SRoundScreens::PanelFigure(const FPainter& P, const FString& Picture, FVector2f Foot, FVector2f Size) const
{
	Figure(P, Picture, Foot, Size, Ink, false);
}
