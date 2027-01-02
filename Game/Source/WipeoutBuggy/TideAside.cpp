// Some towers are wider than their place, and a wide one right beside the road leans over it, so nobody sees who walks there. It then stands a little further back, with its stage.
// Only the picture moves: what it reaches, and where a click finds it, stays where the match has it.
#include "TideCrew.h"
#include "TideMarks.h"
#include "TowerActor.h"

namespace TideAsideLocal
{
	constexpr float RoadHalf = 33.f, Most = 24.f; // pixels of the board
}

void ATideCrew::StepAside(const Tide::Structure& S, FTowerShown& Shown, const ATowerActor& T, float Dt)
{
	using namespace TideAsideLocal;
	const int32 Looks = bStepAside ? 1 + S.A + S.B * 7 + (S.Merge + 1) * 49 + (S.bLegend ? 1000 : 0) + (S.bPacked ? 2000 : 0) + FMath::RoundToInt(FTideMarks::Room() * 20.f) * 4000 : 0;
	if (Looks != Shown.AsideLooks) { Shown.AsideLooks = Looks; Shown.AsideWait = .25f; }
	else if (Shown.AsideWait > 0.f && (Shown.AsideWait -= Dt) <= 0.f)
	{
		// Everything that shows, as points on the board around its middle.
		TArray<Tide::Point> Outline;
		const FVector Middle = Shown.Merge >= 0 ? Shown.Stand : T.GetActorLocation();
		const auto Add = [&](const FBox& Box)
		{
			if (!Box.IsValid || Box.GetExtent().Size2D() > 2500.) return;
			for (int32 i = 0; i < 9; ++i) if (i != 4)
			{
				const FVector P = Box.GetCenter() + FVector(i % 3 - 1, i / 3 - 1, 0) * Box.GetExtent() - Middle;
				Outline.Add({ float(P.Y) / Unit, -float(P.X) / Unit });
			}
		};
		if (T.Pieces.IsEmpty()) T.ForEachComponent<UStaticMeshComponent>(false, [&Add](const UStaticMeshComponent* M) { if (M->IsVisible()) Add(M->Bounds.GetBox()); });
		else for (int32 i = 0; i < T.Pieces.Num(); ++i) if (T.Pieces[i].Mesh && T.IsPieceVisible(i)) Add(T.Pieces[i].Mesh->GetBoundingBox().TransformBy(T.PieceWorldTransform(i)));
		const auto Over = [&](const Tide::Point& Moved)
		{
			float Sum = 0.f, Worst = 0.f;
			for (const Tide::Point& P : Outline) { const float In = FMath::Max(RoadHalf - Match->From(S.Pos + Moved + P), 0.f); Sum += In; Worst = FMath::Max(Worst, In); }
			// Not into the one next to it.
			for (const Tide::Structure& O : Match->Towers) if (O.Id != S.Id && O.Star < 0) Worst += 2.f * FMath::Max(FMath::Min(Tide::Distance(S.Pos, O.Pos), 95.f) - Tide::Distance(S.Pos + Moved, O.Pos), 0.f);
			return Worst + (Outline.Num() ? Sum / Outline.Num() : 0.f);
		};
		Tide::Point Best{ 0, 0 };
		float Least = Over(Best);
		if (Looks && Least > 1.f) for (float Far = 6.f; Far <= Most; Far += 6.f) for (int32 i = 0; i < 16; ++i)
		{
			const float A = i * UE_TWO_PI / 16.f;
			const Tide::Point Try{ FMath::Cos(A) * Far, FMath::Sin(A) * Far };
			if (const float Is = Over(Try) + Far * .25f; Is < Least) { Least = Is; Best = Try; }
		}
		Shown.AsideTo = At(S.Pos + Best) - At(S.Pos);
	}
	Shown.Aside = Shown.bAsideNew ? Shown.AsideTo : FMath::VInterpTo(Shown.Aside, Shown.AsideTo, Dt, 4.f);
	if (!Shown.AsideTo.IsZero() || Shown.AsideWait <= 0.f) Shown.bAsideNew = false;
}
