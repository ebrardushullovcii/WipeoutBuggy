// The build camera draws the same three-quarter, tier-specific figures as the cards.
// Their centres are screen targets only. Building, merging and range always use the actual feet.
#include "RoundScreens.h"
#include "ClamAct.h"
#include "GameData.h"
#include "MergedTowers.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TowerActor.h"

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
	const float CloseUp = FMath::Clamp((MaxZoom / FMath::Max(Zoom, 1.f) - 1.f) * .65f, 0.f, 1.f);
	const float High = FigureHeight * (1.f + .73f * CloseUp);
	const float Right = RackWidth();
	const bool bPlace = !Pick.IsNone() && FBuildRules::bAnywhere;
	const int32 Obstacles = TagBoxes.Num();
	TSet<const ATowerActor*> Merged;
	for (ATowerActor* T : Round->AllTowers())
	{
		if (!T || !T->Site || MergedTowers::IsMerged(*T)) continue;
		const ATowerActor* Whole = MergedTowers::Whole(*Round, *T);
		// A merged pair keeps both sites but appears only once, at its shared base.
		if (Whole && Merged.Contains(Whole)) continue;
		if (Whole) Merged.Add(Whole);
		const ATowerActor& Show = Whole ? *Whole : *T;
		const int32 Site = T->Site - Round->Map().Sites.GetData();
		const FName Id(*FString::Printf(TEXT("Tower%d"), Site));
		const FVector World = Show.GetActorLocation();
		const FVector2f Virtual((World.X - LookAt.X) * .11f + W * .5f, (World.Y - LookAt.Y) * .11f + H * .45f);
		const auto Open = [this, T] { PickTower(*T); };
		FVector2f Foot;
		if (!Project(World, Foot) || Foot.X < 0 || Foot.X > W || Foot.Y < 0 || Foot.Y > H)
		{
			if (!bPlace) Spots.Add({ Id, { -900, -900 }, { 1, 1 }, Open, true, Virtual });
			continue;
		}
		const bool bOn = Spots.Is(Id) && (!bMouse || bOver) && !OnGround() && !bPlace;
		const bool bTeam = bGroup && Chosen.IsValid() && !Whole && T->Info == Chosen->Info &&
			(GroupTier ? T->CanReach(GroupPath, GroupTier) : T->NextPath() != INDEX_NONE);
		const bool bLit = bOn || (T == Chosen.Get() && !bGroup) || bTeam;
		const FLinearColor Rim = bTeam ? Purple : bLit ? Mustard : Show.IsBroken() ? Red : Cream;
		const FString Picture = TowerPicture(Show);
		const FFigureBounds* Bounds = BoundsOf(Picture);
		const FVector2f Native = Bounds ? Bounds->Size : FVector2f(1, 1);
		const float Height = bFigures ? High : 34.f;
		const float Width = bFigures ? FMath::Clamp(Height * Native.X / FMath::Max(Native.Y, 1.f), Height * .48f, Height * .93f) : 36.f;
		const FVector2f Size(Width, Height);
		const float Rad = FMath::Clamp(Width * .48f, 23.f, 38.f);
		const FVector2f Half(Width * .5f + 5.f, Height * .5f + 4.f);
		const FVector2f Want = Foot - FVector2f(0, Height * .5f - 6.f);
		FVector2f Body = Want;
		if (bFigures && Foot.X < Right && Foot.Y < MapBottom() + 70.f)
		{
			// The previous figures occupy rectangles. Keep the exact centres of empty pads clickable.
			TArray<FBox2f> Taken;
			for (int32 I = 0; I < TagBoxes.Num(); ++I)
			{
				const FBox2f& Box = TagBoxes[I];
				const FVector2f Keep = I < Obstacles && Box.GetSize().X <= 11.f ? FVector2f(10, 10) : Half;
				if (FVector2f::Distance(Box.GetCenter(), Want) <= 4.f * Height)
					Taken.Add(FBox2f(Box.Min - Keep, Box.Max + Keep));
			}
			const FBox2f Room({ Half.X + 4.f, 128.f + Half.Y }, { Right - Half.X - 4.f, MapBottom() + 18.f - Half.Y });
			FVector2f Free;
			if (SignRoom::Nearest(Want, Room, Taken, Free) && FVector2f::Distance(Want, Free) <= Height * 1.45f) Body = Free;
		}
		const FVector2f BaseAt = Body + FVector2f(0, Height * .5f - 6.f);
		if (bFigures)
		{
			if (FVector2f::Distance(BaseAt, Foot) > Rad * .6f)
			{
				const TArray<FVector2f> Link{ Foot, BaseAt };
				P.Line(Link, Ink, 4); P.Line(Link, Rim, 2); P.Circle(Foot, 4, Rim, 1.5f, Ink);
			}
			Base(P, BaseAt, Rad, Rim);
			Figure(P, Picture, BaseAt, Size, Rim, bLit);
		}
		const float K = TagScale * .009f;
		const FVector2f Badge = BaseAt + FVector2f(Rad * .77f, 2);
		const int32 Level = T->Tier[0] + T->Tier[1];
		P.Circle(Badge, 15.f * K, Show.IsBroken() ? Red : Navy, 2.f * K, Rim);
		P.Text(Show.IsBroken() ? TEXT("!") : FString::FromInt(Level), Badge - FVector2f(0, 13) * K, EFont::Black, 21.f * K, Cream, EAlign::Center);
		const float Cost = T->bSaves && !Whole ? T->BarSize() : 0.f;
		if (Cost > 0 && T->Bar > 0)
			P.Bar(BaseAt + FVector2f(-Rad, 6), { Rad * 1.35f, 6 }, FMath::Clamp(T->Bar / Cost, 0.f, 1.f), Hex(0xC79AFF), 3.f, false);
		if (Show.Health < Show.MaxHealth && !Show.IsBroken())
			P.Bar(BaseAt + FVector2f(-Rad, 13), { Rad * 1.35f, 6 }, Show.Health / FMath::Max(Show.MaxHealth, 1.f), Red, 3.f, false);
		if ((T->HasGoal() && bGoalFlags && !Whole) || bTeam)
		{
			const FVector2f Flag = BaseAt - FVector2f(Rad + 5, 14);
			P.Outlined(Flag - FVector2f(2, 2), { 6, 25 }, Cream, 2, 1);
			const TArray<FVector2f> Pennant{ Flag, Flag + FVector2f(24, 0), Flag + FVector2f(19, 8), Flag + FVector2f(24, 16), Flag + FVector2f(0, 16), Flag };
			P.Shape(Pennant, Purple); P.Line(Pennant, Ink, 2);
		}
		ATowerActor* Other = nullptr; FMergeInfo Merge;
		const bool bMerge = MergedTowers::Offered(*Round, *T, Other, Merge);
		if ((T->bFree && !Whole) || bMerge) P.Star(BaseAt - FVector2f(Rad, 32), 13, bMerge ? Mustard : Hex(0xBA91FF));
		if (bOn && !bHeld)
		{
			FString State = T->bTowed ? TEXT("On the hook") : Show.IsBroken() ? TEXT("Repair") : bMerge ? TEXT("Merge") :
				T->bFree && !Whole ? TEXT("Free upgrade") : FString::Printf(TEXT("Tiers %d + %d"), T->Tier[0], T->Tier[1]);
			if (T->HasGoal() && !Whole) State += FString::Printf(TEXT("   /   Goal: %s"), *T->Info->Upgrades[T->GoalPath][T->GoalTier - 1].DisplayName);
			if (Cost > 0) State += FString::Printf(TEXT("   /   %d of %d XP saved"), FMath::FloorToInt(T->Bar), FMath::RoundToInt(Cost));
			TowerDetail = Show.Info->DisplayName + TEXT("   /   ") + State;
			if (!bDetailsBelow) SpotSays = { TowerDetail, Body, true, 0.f };
		}
		TagBoxes.Add(FBox2f(Body - Half, Body + Half));
		TowerButtons.Add({ Id, Body, HitRadius });
		if (!bPlace) Spots.Add({ Id, Body - Half, Half * 2.f, Open, true, Virtual });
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
	if (!bDragCards || !bMouse || !bOver || !IsMapOpen()) return NAME_None;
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
	else if (!bOver && OnGround() && Pixels.Y < MapBottom() * Owner->ViewScale()) ChooseGround();
	else Pick = NAME_None;
}

void SRoundScreens::Released(const FKey& Key)
{
	if (RepeatKey != Key) return;
	RepeatKey = FKey();
	if (bRepeated && !bPinned) Pick = NAME_None;
	bRepeated = false;
}

void SRoundScreens::AfterBuild(ATowerActor* T)
{
	bHeld = false; Pad = INDEX_NONE;
	const bool Repeat = bRepeat && (bPinned || RepeatKey.IsValid() || (Owner.IsValid() &&
		(Owner->IsInputKeyDown(EKeys::LeftShift) || Owner->IsInputKeyDown(EKeys::RightShift))));
	Pick = Repeat && FClam::Purse(*Round) >= T->Info->BuildXp ? T->Info->Name : NAME_None;
	bRepeated = !Pick.IsNone() && RepeatKey.IsValid();
	if (Pick.IsNone()) bPinned = false;
	Spots.Focus(FName(*FString::Printf(TEXT("Tower%d"), int32(T->Site - Round->Map().Sites.GetData()))));
}

void SRoundScreens::StepTower(FVector2f Direction)
{
	if (!IsMapOpen() || !Chosen.IsValid() || bGroup) { Step(Direction); return; }
	// The stick changes tower, D-pad explores its controls. Never buy on a stick movement.
	bMouse = bCentre = false;
	const FVector Start = Chosen->GetActorLocation();
	const FVector2f Across(-Direction.Y, Direction.X);
	ATowerActor* Best = nullptr;
	float Score = MAX_flt;
	for (ATowerActor* T : Round->AllTowers())
	{
		if (!T || T == Chosen.Get() || MergedTowers::IsMerged(*T)) continue;
		const FVector Diff = T->GetActorLocation() - Start;
		const FVector2f D(Diff.X, Diff.Y);
		const float Along = D | Direction, Cost = Along + 2.6f * FMath::Abs(D | Across);
		if (Along > 1.f && Cost < Score) { Best = T; Score = Cost; }
	}
	if (Best) { PickTower(*Best); Round->Noise2D("DuckHop", .6f); }
}


void SRoundScreens::PanelFigure(const FPainter& P, const FString& Picture, FVector2f Foot, FVector2f Size) const
{
	Figure(P, Picture, Foot, Size, Ink, false);
}
