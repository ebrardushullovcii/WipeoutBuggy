#include "FlopCrater.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "FxField.h"
#include "Engine/StaticMesh.h"
#include "Misc/PackageName.h"
#include "PropArt.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TuneMenu.h"

namespace FlopCraterArt
{
	// As in the art's README: the crater grows in a tenth of a second, the judges come a quarter of a second later from 2.3 m below, and at the end they go first.
	constexpr float Grows = .1f, JudgesAfter = .25f, JudgesTake = .2f, JudgesDeep = 230.f, Sinks = .5f, SinksBy = 100.f;
	constexpr float Arm = 180.f, Rim = 260.f, MostLift = 30.f;

	struct FCraterGround { const TCHAR* Name; FColor Top, Soil; };
	/** The art's starting values. The first is for every map without a row of its own. */
	const FCraterGround Grounds[] = {
		{ TEXT("Dirt road"), FColor(0xe1, 0xb1, 0x7b), FColor(0xed, 0x98, 0x5f) }, { TEXT("Sand"), FColor(0xe9, 0xbd, 0x7c), FColor(0xed, 0x98, 0x5f) },
		{ TEXT("Grass"), FColor(0x7f, 0xb5, 0x48), FColor(0xc9, 0x8a, 0x5a) }, { TEXT("Mud"), FColor(0x8f, 0x55, 0x35), FColor(0xa8, 0x68, 0x3f) },
		{ TEXT("Redwater's desert"), FColor(0xd9, 0x82, 0x5a), FColor(0xd0, 0x68, 0x3f) }, { TEXT("The dam's lake bed"), FColor(0xb9, 0xc4, 0xa6), FColor(0x8f, 0x9a, 0x8c) } };

	static const FCraterGround& Of(FName Map)
	{
		if (FFlopCrater::Ground > 0) return Grounds[FMath::Clamp(FFlopCrater::Ground - 1, 0, 5)];
		return Grounds[Map == "Redwater" ? 4 : Map == "Dam" ? 5 : 0];
	}
	static float Soft(float A) { A = FMath::Clamp(A, 0.f, 1.f); return A * A * (3.f - 2.f * A); }
}

void FFlopCrater::Advance(ARoundGame& Round, float Dt)
{
	if (T < 0.f) return;
	const float Was = T;
	T += Dt;
	if (!bOn || !bJudges || LandedIn != Round.Serial) return;
	if (Was < FlopCraterArt::JudgesAfter && T >= FlopCraterArt::JudgesAfter) Round.Detail("flop_judges", Lies.GetLocation(), 1.5f);
	if (Was < Stays && T >= Stays) Round.Detail("flop_judges_leave", Lies.GetLocation(), 1.5f);
}

void FFlopCrater::Land(ARoundGame& Round, const FVector& At, float Yaw, float CarSize)
{
	if (!bOn || !Round.Crowd()) return;
	using namespace FlopCraterArt;
	ACrowd* C = Round.Crowd();
	const float Big = FMath::Max(CarSize * Size, .1f), From = At.Z + 150.f;
	const FVector2f Mid(At.X, At.Y);
	const auto High = [&](const FVector2f& Off) { return C->Ground(Mid + Off * Big, From); };
	// Tilted with the ground, measured 1.8 m to each side.
	const float Z = High(FVector2f::ZeroVector);
	const float DX = (High(FVector2f(Arm, 0)) - High(FVector2f(-Arm, 0))) / (2.f * Arm * Big), DY = (High(FVector2f(0, Arm)) - High(FVector2f(0, -Arm))) / (2.f * Arm * Big);
	const FVector Up = FVector(-DX, -DY, 1.f).GetSafeNormal();
	// Then lifted over the highest of 8 more points under its edge, by 0.3 m at most.
	float Lift = 0.f;
	for (int32 i = 0; i < 8; ++i)
	{
		const float A = (i + .5f) * PI / 4.f;
		const FVector2f Off(FMath::Cos(A) * Rim, FMath::Sin(A) * Rim);
		Lift = FMath::Max(Lift, High(Off) - (Z + (DX * Off.X + DY * Off.Y) * Big));
	}
	Lies = FTransform(FQuat::FindBetweenNormals(FVector::UpVector, Up) * FPropArt::Facing(Yaw), FVector(At.X, At.Y, Z + FMath::Min(Lift, MostLift)), FVector(Big));
	const FCraterGround& G = Of(Round.MapName());
	Top = FLinearColor(G.Top); Soil = FLinearColor(G.Soil);
	LandedIn = Round.Serial;
	T = 0.f;
}

void FFlopCrater::Ask(ARoundGame& Round)
{
	if (bAsked || !Round.Fx()) return;
	bAsked = true;
	const TCHAR* Names[2] = { TEXT("Crater"), TEXT("Crater_Judges") };
	for (int32 i = 0; i < 2; ++i)
	{
		const FString Pkg = FString::Printf(TEXT("/Game/Art/Tricks/%s"), Names[i]);
		if (!FPackageName::DoesPackageExist(Pkg)) continue;
		// Six numbers for the crater: the colour of the ground it lies on, and of the soil under it. The judges keep their own.
		if (UStaticMesh* Mesh = LoadObject<UStaticMesh>(nullptr, *(Pkg + TEXT(".") + Names[i]), nullptr, LOAD_NoWarn | LOAD_Quiet)) Pools[i].Mesh = FInstancePool::Make(Round.Fx(), Mesh, i == 0 ? 6 : 0, i == 1, false, 1);
	}
}

void FFlopCrater::Draw(ARoundGame& Round)
{
	using namespace FlopCraterArt;
	// For films and tests: -FlopCrater=6 puts one under the car every six seconds.
	static const float Every = [] { float E = 0.f; FParse::Value(FCommandLine::Get(), TEXT("FlopCrater="), E); return E; }();
	if (Every > 0.f && T < 0.f && Round.GetWorld() && Round.GetWorld()->GetTimeSeconds() > Next) { Next = Round.GetWorld()->GetTimeSeconds() + Every; bNow = true; }
	if (bNow)
	{
		bNow = false;
		if (const ABuggyPawn* Car = Round.Car()) Land(Round, Car->GetActorLocation(), Car->GetActorRotation().Yaw, Car->GetSize());
	}
	if (LandedIn != Round.Serial) T = -1.f;
	if (T < 0.f && !bShown) return;
	Ask(Round);
	const float Down = Stays + JudgesTake, Gone = Down + Sinks;
	if (T >= Gone || !bOn) T = -1.f;
	for (FInstancePool& P : Pools) if (P.Mesh) P.Begin();
	bShown = T >= 0.f;
	if (bShown)
	{
		const FVector Up = Lies.GetRotation().GetUpVector();
		const float Sunk = Soft((T - Down) / Sinks), Grown = FMath::Lerp(.7f, 1.f, FMath::Clamp(T / Grows, 0.f, 1.f));
		if (Pools[0].Mesh)
		{
			const float Paint[6] = { Top.R, Top.G, Top.B, Soil.R, Soil.G, Soil.B };
			Pools[0].Add(FTransform(Lies.GetRotation(), Lies.GetLocation() - Up * (SinksBy * Sunk * Lies.GetScale3D().Z), Lies.GetScale3D() * Grown), Paint);
		}
		if (Pools[1].Mesh && bJudges && T >= JudgesAfter && T < Down)
		{
			// Up with a small bounce, down without one.
			const float In = FMath::Clamp((T - JudgesAfter) / JudgesTake, 0.f, 1.f), Out = FMath::Clamp((T - Stays) / JudgesTake, 0.f, 1.f);
			const float Bounce = In < 1.f ? 0.f : .08f * FMath::Exp(-(T - JudgesAfter - JudgesTake) * 9.f) * FMath::Sin((T - JudgesAfter - JudgesTake) * 28.f);
			const float Deep = JudgesDeep * (1.f - Soft(In) + Soft(Out)) - JudgesDeep * Bounce;
			Pools[1].Add(FTransform(Lies.GetRotation(), Lies.GetLocation() - Up * (Deep * Lies.GetScale3D().Z), Lies.GetScale3D()));
		}
	}
	for (FInstancePool& P : Pools) if (P.Mesh) P.End();
}

// ---------------------------------------------------------------- the F1 menu

static FTunePageMaker FlopCraterLines(TEXT("Trick"), 42, [](FTunePage& P, UTunePanel&)
{
	P.Switch(TEXT("Belly flop: leaves a crater"), "FlopCrater", [] { return FFlopCrater::bOn; }, [](bool b) { FFlopCrater::bOn = b; }).Starts(1);
	P.Switch(TEXT("Belly flop: three crabs judge it"), "FlopJudges", [] { return FFlopCrater::bJudges; }, [](bool b) { FFlopCrater::bJudges = b; }).Starts(1);
	P.Number(TEXT("Belly flop: the crater stays for"), TEXT("s"), "FlopCraterStays", 0.5, 0.5, 30, 1, [] { return double(FFlopCrater::Stays); }, [](double V) { FFlopCrater::Stays = float(V); }).Starts(4);
	P.Number(TEXT("Belly flop: size of the crater"), TEXT("%"), "FlopCraterSize", 10, 30, 300, 0, [] { return FFlopCrater::Size * 100.0; }, [](double V) { FFlopCrater::Size = float(V / 100.0); }).Starts(100);
	P.Choice(TEXT("Belly flop: the crater's ground"), "FlopCraterGround", [] { TArray<FString> Out{ TEXT("The map's own") }; for (const FlopCraterArt::FCraterGround& G : FlopCraterArt::Grounds) Out.Add(G.Name); return Out; },
		[] { return FFlopCrater::Ground; }, [](int32 I) { FFlopCrater::Ground = FMath::Clamp(I, 0, 6); });
	P.Action(TEXT("Belly flop: a crater here"), [] { FFlopCrater::bNow = true; });
});
