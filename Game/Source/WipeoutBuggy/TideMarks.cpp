#include "TideMarks.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/Material.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "TowerActor.h"
#include "TowerArt.h"
#include "TunePanel.h"

// As far apart as fifteen colors can be on green grass and brown roads, and light next to dark, so that they also differ for whoever can't tell red from green.
// The rim of the stage is the second sign, see TideMarksLocal::Rims. harness/tide/colors.py measures both.
const FLinearColor FTideMarks::Towers[Tide::Kinds] = {
	{ .008f, .08f, .78f }, // water cannon: royal blue
	{ .28f, .83f, 1.f },   // freezer: ice
	{ .0f, .46f, .33f },   // giant fan: sea green
	{ 1.f, .74f, .01f },   // lightning: lemon
	{ 1.f, .1f, .39f },    // decoy: pink
	{ .1f, .017f, .46f },  // whirlpool: indigo
	{ .22f, .8f, .01f },   // ramp: lime
	{ .72f, .012f, .012f }, // lighthouse: signal red
	{ 1.f, .22f, .0f },    // lifeguard: orange
	{ .56f, .022f, .74f }, // Max Volume: magenta
	{ .35f, .28f, 1.f },   // Auntie Ouch: periwinkle
	{ .24f, .01f, .03f },  // Sublet: burgundy
	{ .01f, .2f, .035f },  // Tank Topps: forest green
	{ .36f, .135f, .024f }, // Norbert: the brown of his signs
	{ .92f, .86f, .74f }   // Clamantha: pearl
};
namespace TideMarksLocal
{
	/** Towers that may look alike to somebody stand on different rims: smooth, with knobs, or with dark stripes. */
	enum class ERim : uint8 { Smooth, Knobs, Stripes };
	constexpr ERim Rims[Tide::Kinds] = { ERim::Stripes, ERim::Smooth, ERim::Smooth, ERim::Smooth, ERim::Knobs, ERim::Knobs, ERim::Knobs, ERim::Stripes, ERim::Stripes, ERim::Smooth, ERim::Stripes, ERim::Stripes, ERim::Smooth, ERim::Knobs, ERim::Knobs };
	/** More light for those whose own paint is mostly grey, brown or black. Without it the evening turns them to mud. */
	float Lift(int Kind, const FString& Mesh) { return Mesh.Contains(TEXT("S6_Roads")) ? 3.5f : Kind == Tide::Signpost || Kind == Tide::Shirt ? 1.6f : Kind == Tide::Urchin ? 1.35f : 1.f; }
}
// The same ones their names stand on, see FTideBoard::Shade.
const FLinearColor FTideMarks::Merged[Tide::Merges] = {
	{ .05f, .4f, .91f }, { .87f, .1f, .27f }, { .03f, .55f, .14f }, { .81f, .04f, .02f }, { .33f, .77f, .93f }, { .27f, .15f, .81f }, { 1.f, .4f, .52f },
	{ .58f, .08f, .67f }, { .91f, .25f, .01f }, { .91f, .63f, .01f }, { .01f, .39f, .48f }, { .06f, .13f, .72f }, { .2f, .1f, 1.f }, { .03f, .34f, .1f }
};

constexpr float TideAll = 1.e6f;
const FTideMarks::FBig FTideMarks::BigThings[Tide::Merges] = {
	{ -500, 500, 1700, 1.f, 450 },         // the slushie cup
	{ -560, 560, TideAll, 1.1f },     // the brushes
	{ -540, 540, 1520, .95f },        // the wheel of fortune
	{ 430, 1650, TideAll, 1.f },      // whoever sits over the water
	{ -680, 680, TideAll, 1.f },      // the globe
	{ -TideAll, TideAll, TideAll, .8f }, // the monster
	{ -1600, -480, TideAll, 1.f },    // the ice cream
	{ 480, 1900, TideAll, .9f },      // the hair
	{ -480, 480, 1650, .9f, 1300 },   // Walter, who stands on a beam between the two
	{ -540, 540, TideAll, 1.1f },     // the lamp
	{ -TideAll, TideAll, TideAll, .68f }, // the slide
	{ -440, 1350, TideAll, .9f, 250 },     // the booth with its sign
	{ -TideAll, TideAll, TideAll, .66f }, // the pool
	{ -TideAll, TideAll, TideAll, .9f }  // the two coaches
};

namespace
{
	const FLinearColor TideGold(1.f, .5f, .03f), TideCream(.85f, .74f, .55f), TideInk(.012f, .02f, .05f);
}

void FTideMarks::Setup(AActor* InOwner) { Clear(); Owner = InOwner; }

void FTideMarks::Clear()
{
	for (FInstancePool& S : Shapes) { if (S.Mesh && IsValid(S.Mesh)) S.Mesh->DestroyComponent(); S = FInstancePool(); }
	// The towers' models outlive this, and whoever dyes them next has to find them as they came. Else they get darker with every game.
	for (const FDyed& D : All) if (UMaterialInstanceDynamic* M = D.Paint.Get()) M->SetVectorParameterValue(D.Name, D.Was);
	Seen.Reset(); Paints.Reset(); Cuts.Reset(); All.Reset();
	WasStrong = WasBright = WasLifted = -1.f;
}

FTideMarks::FPen FTideMarks::Pool(EShape Kind, const FLinearColor& Color, float Glow)
{
	FInstancePool& S = Shapes[uint8(Kind)];
	if (!S.Mesh)
	{
		static const TCHAR* const ShapeNames[] = { TEXT("Cylinder"), TEXT("Sphere"), TEXT("Cube"), TEXT("Cone") };
		const TCHAR* Shape = ShapeNames[uint8(Kind)];
		UMaterialInterface* Paint = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Art/Materials/M_TideMarks.M_TideMarks"));
		if (UStaticMesh* Model = Cast<UStaticMesh>(FSoftObjectPath(FString::Printf(TEXT("/Engine/BasicShapes/%s.%s"), Shape, Shape)).TryLoad()))
			S.Mesh = FInstancePool::Make(Owner.Get(), Model, 4, true, true, 64, Paint);
		S.Begin();
	}
	return { S, { Color.R * .75f, Color.G * .75f, Color.B * .75f, Glow } };
}

void FTideMarks::Begin() { for (FInstancePool& S : Shapes) S.Begin(); }
void FTideMarks::End()
{
	for (FInstancePool& S : Shapes) if (S.Mesh) S.End();
	if (bWasOne != bOneThing)
	{
		bWasOne = bOneThing;
		for (const auto& C : Cuts) if (UMaterialInstanceDynamic* M = C.Value.Get()) { const FBig& B = BigOf(C.Key.Value); M->SetVectorParameterValue("Only", FLinearColor(B.From, B.To, B.Over, 0.f)); }
	}
	if (WasStrong == Strong && WasBright == Bright && WasLifted == Lifted) return;
	WasStrong = Strong; WasBright = Bright; WasLifted = Lifted;
	for (const FDyed& D : All) if (UMaterialInstanceDynamic* M = D.Paint.Get()) M->SetVectorParameterValue(D.Name, Mix(D));
}

void FTideMarks::Count(int32 Many, float Dt)
{
	const float Full = FMath::Clamp((Many - 7) / 9.f, 0.f, 1.f) * Thins, Want = 1.f - .22f * Full;
	Roomy = FMath::Abs(Roomy - Want) < .004f ? Want : FMath::FInterpTo(Roomy, Want, Dt, 3.f);
	Flags = FMath::FInterpTo(Flags, FMath::Max(1.f - .8f * Full, 0.f), Dt, 6.f);
	// A whole team at once is a saved game, and nobody has just been upgraded.
	if (Many > Before + 3) { Flags = FMath::Max(1.f - .8f * Full, 0.f); Roomy = Want; Calm = 2.f; }
	Before = Many; Calm = FMath::Max(Calm - Dt, 0.f);
}

void FTideMarks::Stage(const Tide::Structure& S, const FVector& Foot, double Top, float Size, float Clock, float Pop)
{
	const bool bMerged = S.Merge >= 0;
	const FLinearColor Color = Of(S), Second = bMerged ? Towers[FMath::Clamp(S.Mate.Type, 0, Tide::Kinds - 1)] : Color;
	const int32 Most = bMerged ? FMath::Max(FMath::Max(S.A, S.B), FMath::Max(S.Mate.A, S.Mate.B)) : FMath::Max(S.A, S.B);
	const float Wide = (bMerged ? 1340.f : S.bLegend ? 1480.f : 1130.f) * (1.f + .12f * Pop) * Roomy;
	const auto Drum = [&](const FLinearColor& C, float Across, float From, float To, float Glow = 0.f)
	{
		Pool(EShape::Cylinder, C, Glow).Add(FTransform(FQuat::Identity, Foot + FVector(0, 0, (From + To) * .5f), FVector(Across / 100.f, Across / 100.f, (To - From) / 100.f)));
	};
	if (bStages)
	{
		// A dark foot, a rim that turns gold in the middle of a path, and the color on top.
		Drum(TideInk, Wide, -60.f, 40.f);
		Drum(FLinearColor(.2f, .085f, .04f), Wide * .94f, -900.f, -60.f); // what shows where the ground falls away
		Drum(Most >= 3 ? TideGold : TideCream, Wide * .97f, 40.f, 95.f, Most >= 6 ? .25f : 0.f);
		Drum(Color, Wide * .88f, 95.f, 130.f);
		if (bMerged) Drum(Second, Wide * .97f, -20.f, 42.f);
		else if (const TideMarksLocal::ERim Rim = TideMarksLocal::Rims[FMath::Clamp(S.Type, 0, Tide::Kinds - 1)]; Rim == TideMarksLocal::ERim::Knobs)
		{
			for (int32 i = 0; i < 8; ++i)
			{
				const float A = (i + .5f) * PI / 4.f;
				Pool(EShape::Sphere, Color).Add(FTransform(FQuat::Identity, Foot + FVector(FMath::Cos(A), FMath::Sin(A), 0) * (Wide * .48f) + FVector(0, 0, 70.f), FVector(1.7f, 1.7f, 1.2f)));
			}
		}
		else if (Rim == TideMarksLocal::ERim::Stripes)
		{
			for (int32 i = 0; i < 6; ++i) Pool(EShape::Cube, TideInk).Add(FTransform(FRotator(0, i * 30.f + 15.f, 0), Foot + FVector(0, 0, 69.f), FVector(Wide * .972f / 100.f, .95f, .6f)));
		}
		if (S.bLegend)
		{
			// A wide golden step around it, with lamps that run in a circle.
			Drum(TideGold, Wide * 1.16f, -60.f, 28.f, .2f);
			for (int32 i = 0; i < 12; ++i)
			{
				const float A = i * PI / 6.f, Lit = FMath::Square(.5f + .5f * FMath::Sin(Clock * 4.f - i * PI / 3.f));
				Pool(EShape::Sphere, TideCream, .9f).Add(FTransform(FQuat::Identity, Foot + FVector(FMath::Cos(A), FMath::Sin(A), 0) * (Wide * .54f) + FVector(0, 0, 55.f), FVector(.55f + .5f * Lit)));
			}
		}
	}
	if (!bCrowns) return;
	// One flag for each side: left is the first path, right the second. It gets longer with the first three steps and climbs with the others.
	const int32 Steps[] = { bMerged ? FMath::Max(S.A, S.B) : S.A, bMerged ? FMath::Max(S.Mate.A, S.Mate.B) : S.B };
	// A lamp at the front of the stage for every step it has made, to the left for the first path and to the right for the second. The newest one blinks.
	if (bStages && !bFromTheCar) for (int32 Side = 0; Side < 2; ++Side) for (int32 i = 0; i < FMath::Min(Steps[Side], 6); ++i)
	{
		const float Freed = 1.f - FMath::Min(Flags, 1.f), A = FMath::DegreesToRadians(32.f + i * (17.f + 5.f * Freed)), More = 1.f + .25f * Freed, Big = More * (i + 1 == Steps[Side] ? 1.75f + .2f * FMath::Sin(Clock * 3.f) + 1.2f * Pop : 1.55f); // beside the number, not behind it
		const FVector At = Foot + FVector(-FMath::Cos(A), (Side ? 1.f : -1.f) * FMath::Sin(A), 0) * (Wide * .455f) + FVector(0, 0, 140.f);
		Pool(EShape::Sphere, TideInk).Add(FTransform(FQuat::Identity, At - FVector(-12.f, 0, 22.f), FVector(Big * 1.28f, Big * 1.28f, Big)));
		Pool(EShape::Sphere, i + 1 > 5 ? TideGold : TideCream, .8f).Add(FTransform(FQuat::Identity, At, FVector(Big)));
	}
	for (int32 Side = 0; Side < 2; ++Side)
	{
		if (Steps[Side] < 1 || bFromTheCar || (Flags < .5f && (Pop < .5f || Calm > 0.f))) continue; // from the road they would only be in the way
		const float Left = Side ? 1.f : -1.f, Cut = Pop < .05f ? Flags : 1.f, High = (Steps[Side] < 3 ? 560.f + 170.f * Steps[Side] : 900.f + 130.f * FMath::Min(Steps[Side], 6)) * (.4f + .6f * Cut);
		const FVector At = Foot + FVector(-Wide * .1f, 0, 0) + FVector(0, Left * Wide * .46f, 0);
		Pool(EShape::Cylinder, TideCream).Add(FTransform(FQuat::Identity, At + FVector(0, 0, High * .5f), FVector(.34f, .34f, High / 100.f)));
		Pool(EShape::Sphere, TideGold, .25f).Add(FTransform(FQuat::Identity, At + FVector(0, 0, High + 30.f), FVector(.85f)));
		// Three boards that swing one after the other look like cloth from up there.
		const FLinearColor Cloth = Side ? Second : Color;
		for (int32 i = 0; i < FMath::Min(Steps[Side], 3); ++i)
		{
			const float Sway = 26.f * FMath::Sin(Clock * 5.f - i * 1.1f + S.Id) * (i + 1) / 3.f;
			const FQuat Hangs = FRotator(0, Sway * .6f, 0).Quaternion();
			const FVector Board = At + FVector(Sway, Left * (110.f + i * 190.f) * Cut, High - 200.f * Cut);
			const float Tall = (3.7f - i * .55f) * Cut;
			Pool(EShape::Cube, Cloth).Add(FTransform(Hangs, Board, FVector(.14f, 2.05f * Cut, Tall)));
			// A dark hem, and a stripe like a soldier's for each step: one on each board, and a gold second one from the fourth step on.
			for (const float Edge : { -1.f, 1.f }) Pool(EShape::Cube, TideInk).Add(FTransform(Hangs, Board + FVector(0, 0, Edge * Tall * 50.f), FVector(.2f, 2.05f * Cut, .26f * Cut)));
			if (i + 1 == FMath::Min(Steps[Side], 3)) Pool(EShape::Cube, TideInk).Add(FTransform(Hangs, Board + Hangs.RotateVector(FVector(0, Left * 102.f * Cut, 0)), FVector(.2f, .26f * Cut, Tall + .26f * Cut)));
			const bool bTwo = Steps[Side] > 3 + i;
			for (int32 k = 0; k < (bTwo ? 2 : 1); ++k) for (const float Half : { -1.f, 1.f })
			{
				const FVector Slant = FVector(0, Left, -Half).GetSafeNormal(), Mid(-12.f, Left * ((bTwo ? k * 74.f - 37.f : 0.f) + 4.f) * Cut, Half * 42.f * Cut);
				Pool(EShape::Cube, k ? TideGold : Cloth.GetLuminance() > .25f ? TideInk : TideCream, k ? .5f : 0.f).Add(FTransform(Hangs * FQuat::FindBetweenNormals(FVector::YAxisVector, Slant), Board + Hangs.RotateVector(Mid), FVector(.12f, 1.4f * Cut, .36f * Cut)));
			}
		}
	}
	if (Most < 6) return;
	// The last step: a gold crown over its head, turning.
	const float Turn = Clock * 50.f, R = (S.bLegend ? 330.f : 215.f) * (1.f + .6f * Pop);
	// Gold sparks fly around a legend, up and down.
	if (S.bLegend) for (int32 i = 0; i < 8; ++i)
	{
		const float A = FMath::DegreesToRadians(-Clock * 70.f + i * 45.f);
		const FVector At = Foot + FVector(FMath::Cos(A) * Wide * .6f, FMath::Sin(A) * Wide * .6f, 700.f + 420.f * FMath::Sin(Clock * 1.3f + i * PI * .5f));
		Pool(EShape::Sphere, TideGold, .8f).Add(FTransform(FQuat::Identity, At, FVector(.75f + .2f * FMath::Sin(Clock * 6.f + i))));
		Pool(EShape::Sphere, Color, .8f).Add(FTransform(FQuat::Identity, At + FVector(FMath::Sin(A), -FMath::Cos(A), 0) * 90.f, FVector(.42f)));
	}
	if (S.bLegend && bLegendHeads) return; // somebody stands up there
	Crown(FVector(Foot.X, Foot.Y, Top + 230.f + 35.f * FMath::Sin(Clock * 2.2f + S.Id)), R, Turn, 1.f, Color);
}

void FTideMarks::Crown(const FVector& Head, float R, float Turn, float Size, const FLinearColor& Color)
{
	Pool(EShape::Cylinder, TideGold, .25f).Add(FTransform(FRotator(0, Turn, 0), Head, FVector(R * .02f, R * .02f, .8f * Size)));
	for (int32 i = 0; i < 6; ++i)
	{
		const float A = FMath::DegreesToRadians(Turn + i * 60.f);
		const FVector Tooth = Head + FVector(FMath::Cos(A), FMath::Sin(A), 0) * (R * .86f) + FVector(0, 0, 110.f * Size);
		Pool(EShape::Cone, TideGold, .25f).Add(FTransform(FQuat::Identity, Tooth, FVector(1.1f, 1.1f, 1.85f) * Size));
		Pool(EShape::Sphere, Color, .2f).Add(FTransform(FQuat::Identity, Tooth + FVector(0, 0, 110.f * Size), FVector(.7f * Size)));
	}
}

void FTideMarks::Rank(const FVector& Middle, int32 Level, const FLinearColor& Color, float Clock, float Size, float Pop)
{
	if (Level < 6 || bFromTheCar) return;
	const bool bTop = Level >= Tide::TopLevel;
	const float R = (bTop ? 205.f : 190.f) * Size * (1.f + .25f * Pop);
	// A lamp for each level, in a ring around the car: cream ones first, and all in gold at the top.
	for (int32 i = 0; i < Level; ++i)
	{
		const float A = FMath::DegreesToRadians(Clock * (bTop ? 40.f : 22.f) + i * 360.f / Level), Big = (bTop ? .40f : .36f) * Size * (1.f + .8f * Pop + (bTop ? .18f * FMath::Sin(Clock * 6.f + i * 1.7f) : 0.f));
		const FVector At = Middle + FVector(FMath::Cos(A), FMath::Sin(A), 0) * R + FVector(0, 0, 40.f * Size);
		Pool(EShape::Sphere, TideInk).Add(FTransform(FQuat::Identity, At + FVector(8.f, 0, -14.f) * Size, FVector(Big * 1.3f, Big * 1.3f, Big)));
		Pool(EShape::Sphere, bTop ? TideGold : i % 2 ? Color : TideCream, .9f).Add(FTransform(FQuat::Identity, At, FVector(Big)));
	}
}

void FTideMarks::Buoy(const FVector& Foot, float Size, float Turn, float Lean)
{
	// A lifebuoy that leans back a little, so the camera looks through its hole.
	const FQuat Tips = FRotator(Lean, Turn, 0).Quaternion();
	const float R = 230.f * Size;
	for (int32 i = 0; i < 20; ++i)
	{
		const float A = i * PI / 10.f;
		const FVector At = Foot + FVector(0, 0, R + 60.f * Size) + Tips.RotateVector(FVector(0, FMath::Cos(A), FMath::Sin(A)) * R);
		Pool(EShape::Sphere, i % 5 < 2 ? FLinearColor(1.f, .04f, .015f) : TideCream, .15f).Add(FTransform(FQuat::Identity, At, FVector(1.45f * Size)));
	}
}

void FTideMarks::Bang(const FVector& Over, float Size, float Left, float Clock)
{
	const float Jump = FMath::Abs(FMath::Sin(Clock * FMath::Lerp(16.f, 7.f, Left))), Big = Size * (1.f + .15f * Jump);
	const FLinearColor BangRed(1.f, .03f, .01f);
	const FVector At = Over + FVector(0, 0, 60.f * Jump * Size);
	Pool(EShape::Sphere, BangRed, 1.f).Add(FTransform(FQuat::Identity, At, FVector(1.5f * Big)));
	Pool(EShape::Cone, BangRed, 1.f).Add(FTransform(FRotator(180, 0, 0), At + FVector(0, 0, 330.f * Big), FVector(2.1f, 2.1f, 4.2f) * Big));
	Pool(EShape::Sphere, BangRed, 1.f).Add(FTransform(FQuat::Identity, At + FVector(0, 0, 530.f * Big), FVector(2.05f, 2.05f, 1.2f) * Big));
}

void FTideMarks::Curb(const FVector& Middle, float Yaw, float Long, float Lit, float Size)
{
	const FQuat Lies = FRotator(0, Yaw, 0).Quaternion();
	const FLinearColor Red(.9f, .01f, .004f);
	// On sand a bright red looks pink, so the curb stays deep red with a dark foot, and only the light that runs past shines.
	Pool(EShape::Cube, TideInk).Add(FTransform(Lies, Middle + FVector(0, 0, 8.f * Size), FVector(Long / 100.f, 1.15f * Size, .5f * Size)));
	Pool(EShape::Cube, Red, .3f * Lit).Add(FTransform(Lies, Middle + FVector(0, 0, 35.f * Size), FVector(Long / 100.f, .75f * Size, .9f * Size)));
	Pool(EShape::Sphere, Lit > .55f ? FLinearColor(1.f, .42f, .02f) : Red, .1f + .8f * Lit * Lit).Add(FTransform(Lies, Middle + FVector(0, 0, 95.f * Size), FVector((1.1f + 1.3f * Lit) * Size)));
}

void FTideMarks::Ball(const FVector& At, const FVector& Back, float Size, const FLinearColor& Color)
{
	for (int32 i = 0; i < 4; ++i) Pool(EShape::Sphere, Color, .7f).Add(FTransform(FQuat::Identity, At + Back * (i * 75.f * Size), FVector(Size * (1.f - i * .22f))));
}

void FTideMarks::Suitcase(const FVector& Foot, float Shake)
{
	const FQuat Turn(FRotator(3.f * FMath::Sin(Shake * 21.f), 14.f, 4.f * FMath::Sin(Shake * 17.f)));
	const auto Box = [&](const FLinearColor& C, const FVector& At, const FVector& Size) { Pool(EShape::Cube, C).Add(FTransform(Turn, Foot + Turn.RotateVector(At), Size / 100.f)); };
	const FLinearColor Leather(.34f, .11f, .035f), Strap(.9f, .5f, .08f);
	Box(Leather, FVector(0, 0, 330), FVector(520, 1060, 660));
	Box(TideInk, FVector(0, 0, 350), FVector(540, 1075, 40));
	for (const float Y : { -300.f, 300.f }) Box(Strap, FVector(0, Y, 335), FVector(545, 110, 690));
	Box(TideInk, FVector(0, 0, 790), FVector(70, 330, 55));
	for (const float Y : { -140.f, 140.f }) Box(TideInk, FVector(0, Y, 720), FVector(70, 55, 130));
}

void FTideMarks::Ring(const FVector& Middle, float Radius, float Yaw)
{
	for (int32 i = 0; i < 8; ++i)
	{
		const float A = FMath::DegreesToRadians(Yaw + i * 45.f);
		Pool(EShape::Sphere, i % 2 ? TideCream : FLinearColor(1.f, .03f, .02f)).Add(FTransform(FRotator(0, Yaw + i * 45.f, 0), Middle + FVector(FMath::Cos(A), FMath::Sin(A), 0) * Radius, FVector(.62f, .9f, .62f) * (Radius / 100.f)));
	}
}

void FTideMarks::Sun(const FVector& Middle, float Across, float Clock)
{
	const FLinearColor Yellow(1.f, .62f, .04f), Orange(1.f, .28f, .01f);
	const float Big = Across / 100.f;
	Pool(EShape::Sphere, Yellow, 1.f).Add(FTransform(FQuat::Identity, Middle, FVector(Big)));
	// Around the middle, standing up, so that it is a sun from where the camera looks.
	for (int32 i = 0; i < 12; ++i)
	{
		const float A = Clock * .6f + i * PI / 6.f, Long = (i % 2 ? .55f : .8f) + .08f * FMath::Sin(Clock * 5.f + i);
		const FVector Way = FVector(.6f * FMath::Sin(A), FMath::Cos(A), .8f * FMath::Sin(A)).GetSafeNormal();
		Pool(EShape::Cone, i % 2 ? Orange : Yellow, 1.f).Add(FTransform(FQuat::FindBetweenNormals(FVector::UpVector, Way), Middle + Way * Across * (.52f + Long * .5f), FVector(.3f, .3f, Long) * Big));
	}
}

void FTideMarks::Plate(const FVector& Chest, float Yaw, float Size)
{
	const FVector Front = FRotator(0, Yaw, 0).Vector();
	Pool(EShape::Cylinder, FLinearColor(.28f, .33f, .4f)).Add(FTransform(FRotator(90, Yaw, 0), Chest + Front * 55.f * Size, FVector(1.05f, 1.05f, .12f) * Size));
	Pool(EShape::Sphere, TideGold).Add(FTransform(FQuat::Identity, Chest + Front * 62.f * Size, FVector(.3f) * Size));
}

FLinearColor FTideMarks::Mix(const FDyed& D) const
{
	// The model's own paint stays readable under it, and comes down far enough that the sun can't bleach it.
	const FLinearColor C = FMath::Lerp(FLinearColor::White, D.Color, Strong) * (Bright * FMath::Lerp(1.f, D.Color.A, Lifted)); // the alpha is how much more light it needs
	return FLinearColor(D.Was.R * C.R, D.Was.G * C.G, D.Was.B * C.B, D.Was.A);
}

void FTideMarks::Dye(UMeshComponent& C, const FLinearColor& Color)
{
	bool bKnown = false;
	Seen.Add(&C, &bKnown);
	if (bKnown) return;
	static const FName Names[] = { "Tint", "Tint0", "Tint1", "Tint2", "Tint3", "Tint4", "Tint5", "Tint6", "Tint7" };
	for (int32 i = 0; i < C.GetNumMaterials(); ++i)
	{
		UMaterialInterface* Paint = C.GetMaterial(i);
		// Lamps and glass stay what they are.
		if (!Paint || Paint->GetName().Contains(TEXT("Glow")) || Paint->GetName().Contains(TEXT("Glass")) || Paint->GetName().Contains(TEXT("Beam"))) continue;
		TStrongObjectPtr<UMaterialInstanceDynamic>* Found = Paints.Find({ Paint, Color.ToString() });
		UMaterialInstanceDynamic* M = Found ? Found->Get() : nullptr;
		if (!M)
		{
			UMaterialInstanceDynamic* Own = Cast<UMaterialInstanceDynamic>(Paint);
			const bool bOurs = Own && Own->GetOuter() == Owner.Get();
			// Parts of one model share their paint, and dyed twice it would go black.
			if (bOurs && All.ContainsByPredicate([Own](const FDyed& D) { return D.Paint == Own; })) continue;
			for (const FName Name : Names)
			{
				FLinearColor Was;
				if (!Paint->GetVectorParameterValue(FHashedMaterialParameterInfo(Name), Was)) continue;
				if (!M)
				{
					if (bOurs) M = Own;
					else if (Own) { M = UMaterialInstanceDynamic::Create(Own->Parent ? Own->Parent.Get() : static_cast<UMaterialInterface*>(Own), Owner.Get()); M->CopyParameterOverrides(Own); }
					else M = UMaterialInstanceDynamic::Create(Paint, Owner.Get());
				}
				const FDyed D{ M, Was, Color, Name };
				M->SetVectorParameterValue(Name, Mix(D));
				All.Add(D);
			}
			if (!M) continue;
			if (!bOurs) Paints.Add({ Paint, Color.ToString() }, TStrongObjectPtr<UMaterialInstanceDynamic>(M));
		}
		if (M != Paint) C.SetMaterial(i, M);
	}
}

bool FTideMarks::DyesSkins()
{
	const UMaterialInterface* Paint = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Art/Materials/M_TowerSkin.M_TowerSkin"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	FLinearColor Is;
	return Paint && Paint->GetVectorParameterValue(FHashedMaterialParameterInfo("Dye"), Is);
}

void FTideMarks::DyeOne(UMaterialInstanceDynamic* Paint, FName Name, const FLinearColor& Was, const FLinearColor& Color)
{
	// Several joined meshes of one kind share their paint.
	if (!Paint || All.ContainsByPredicate([&](const FDyed& D) { return D.Paint == Paint && D.Name == Name; })) return;
	const FDyed D{ Paint, Was, Color, Name };
	Paint->SetVectorParameterValue(Name, Mix(D));
	All.Add(D);
}

/** A whole tower in one mesh has one paint for everything. What's a lamp in there knows that itself. */
void FTideMarks::DyeSkin(UMeshComponent& C, int32 Kind)
{
	constexpr float Nobody = -1.f, Roads = 51.f; // the boards on Norbert's post, by their place in tower_parts.json
	for (int32 i = 0; i < C.GetNumMaterials(); ++i)
	{
		UMaterialInstanceDynamic* Paint = Cast<UMaterialInstanceDynamic>(C.GetMaterial(i));
		DyeOne(Paint, "Dye", FLinearColor::White, Towers[Kind].CopyWithNewOpacity(TideMarksLocal::Lift(Kind, FString())));
		DyeOne(Paint, "DyeOne", FLinearColor(1.f, 1.f, 1.f, Kind == Tide::Signpost ? Roads : Nobody), Towers[Kind].CopyWithNewOpacity(TideMarksLocal::Lift(Kind, TEXT("S6_Roads"))));
	}
}

void FTideMarks::Dye(const FTowerArt& Art)
{
	static const TCHAR* const Folders[Tide::Kinds] = { TEXT("WaterCannon"), TEXT("Freezer"), TEXT("GiantFan"), TEXT("LightningTower"), TEXT("Decoy"), TEXT("Whirlpool"), TEXT("RampTower"), TEXT("Lighthouse"),
		TEXT("LifeguardPost"), TEXT("MaxVolume"), TEXT("UrchinNursery"), TEXT("HermitCrab"), TEXT("ShirtCannon"), TEXT("Signpost"), TEXT("Bank") };
	Art.VisitMeshes([this](UInstancedStaticMeshComponent* C)
	{
		if (Seen.Contains(C) || !C->GetStaticMesh()) return;
		const FString Path = C->GetStaticMesh()->GetPathName();
		if (Path.Contains(TEXT("/TowerSkins/")))
		{
			for (int32 K = 0; K < Tide::Kinds; ++K) if (Path.Contains(FString(TEXT("/SM_")) + Folders[K] + TEXT("_"))) DyeSkin(*C, K);
			Seen.Add(C);
			return;
		}
		for (int32 K = 0; K < Tide::Kinds; ++K) if (Path.Contains(FString(TEXT("/")) + Folders[K] + TEXT("/"))) { Dye(*C, Towers[K].CopyWithNewOpacity(TideMarksLocal::Lift(K, Path))); return; }
		Seen.Add(C);
	});
}

UMaterialInterface* FTideMarks::Cut(UMaterialInterface* Paint, int32 Which)
{
	const UMaterialInterface* Base = Paint ? Paint->GetBaseMaterial() : nullptr;
	if (!Base || !Base->GetName().StartsWith(TEXT("M_Merged"))) return Paint;
	TStrongObjectPtr<UMaterialInstanceDynamic>& Copy = Cuts.FindOrAdd({ Paint, Which });
	if (Copy.IsValid()) return Copy.Get();
	const FString Name = TEXT("M_Tide") + Base->GetName().Mid(2);
	UMaterialInterface* Mine = Cast<UMaterialInterface>(FSoftObjectPath(FString::Printf(TEXT("/Game/Art/Materials/%s.%s"), *Name, *Name)).TryLoad());
	if (!Mine) return Paint;
	// It keeps its name, because lamps are found by it.
	UMaterialInstanceDynamic* M = UMaterialInstanceDynamic::Create(Mine, Owner.Get(), MakeUniqueObjectName(Owner.Get(), UMaterialInstanceDynamic::StaticClass(), *Paint->GetName()));
	if (UMaterialInstance* Src = Cast<UMaterialInstance>(Paint)) M->CopyParameterOverrides(Src);
	const FBig& B = BigOf(Which);
	M->SetVectorParameterValue("Only", FLinearColor(B.From, B.To, B.Over, 0.f));
	Copy.Reset(M);
	return M;
}

void FTideMarks::Dye(ATowerActor& MergedTower, int32 Which)
{
	const FLinearColor Color = Merged[FMath::Clamp(Which, 0, Tide::Merges - 1)].CopyWithNewOpacity(Which == 11 || Which == 13 ? 1.5f : 1.f);
	MergedTower.ForEachComponent<UMeshComponent>(false, [this, Which, Color](UMeshComponent* C)
	{
		if (Seen.Contains(C)) return;
		for (int32 i = 0; i < C->GetNumMaterials(); ++i) if (UMaterialInterface* Was = C->GetMaterial(i)) if (UMaterialInterface* Now = Cut(Was, Which); Now != Was) C->SetMaterial(i, Now);
		Dye(*C, Color);
	});
}

void FTideMarks::Tuning(FTunePage& P)
{
	P.Number(TEXT("Towers in their own colour"), TEXT("%"), "TideDye", 5, 0, 100, 0, [] { return double(Strong) * 100.; }, [](double V) { Strong = float(V / 100.); }).Starts(74);
	P.Number(TEXT("Brightness of the towers' paint"), TEXT("%"), "TideDyeBright", 5, 20, 150, 0, [] { return double(Bright) * 100.; }, [](double V) { Bright = float(V / 100.); }).Starts(85);
	P.Number(TEXT("More light for towers with dark paint"), TEXT("%"), "TideDyeLift", 10, 0, 200, 0, [] { return double(Lifted) * 100.; }, [](double V) { Lifted = float(V / 100.); }).Starts(100);
	P.Switch(TEXT("Coloured stages under the towers"), "TideStages", [] { return bStages; }, [](bool b) { bStages = b; }).Starts(1);
	P.Switch(TEXT("Merged towers show only their one big thing"), "TideOneThing", [] { return bOneThing; }, [](bool b) { bOneThing = b; }).Starts(1);
	P.Switch(TEXT("Flags and crowns for upgrades"), "TideCrowns", [] { return bCrowns; }, [](bool b) { bCrowns = b; }).Starts(1);
}
