// The king's great wave at the horizon, and the foam that runs in front of it when it breaks. See DamFinale.h.
#include "DamFinale.h"
#include "EngineUtils.h"
#include "FinalePlan.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/PackageName.h"
#include "Sea.h"

namespace
{
	/** The wave is two kilometres wide and bends around the lake. This is how far its line lies behind its middle, in metres. */
	float Bend(float X) { return FMath::Square(X / 1000.f) * 330.f; }
	/** It is uneven along the way, and lower at its ends. The same numbers as in bake_finale.py. */
	float Swell(float X) { return (1.f + .05f * FMath::Sin(X * .021f) + .035f * FMath::Sin(X * .047f + 1.f)) * (1.f - .45f * FMath::Square(X / 1000.f)); }
	/** From the middle of the great wave to its foot, per metre of height. */
	constexpr float FootShare = 1.2f;
}

void ADamFinale::MakeWave()
{
	const TCHAR* Mesh = TEXT("/Game/Art/Props/Fin_GreatWave");
	if (!FPackageName::DoesPackageExist(Mesh)) { UE_LOG(LogTemp, Warning, TEXT("Finale: the king's wave isn't imported yet, so it can't grow")); return; }
	if (UStaticMesh* M = Cast<UStaticMesh>(FSoftObjectPath(FString(Mesh) + TEXT(".Fin_GreatWave")).TryLoad())) Wave->SetStaticMesh(M);
	if (!Wave->GetStaticMesh()) return;
	WaveLook = Wave->CreateDynamicMaterialInstance(0);
	// The map comes with a still picture of it, 14 metres high.
	for (TActorIterator<AActor> It(GetWorld()); It; ++It)
	{
		if (*It == this) continue;
		for (UActorComponent* C : It->GetComponents())
			if (UStaticMeshComponent* Old = Cast<UStaticMeshComponent>(C); Old && Old->GetStaticMesh() && Old->GetStaticMesh()->GetName().Contains(TEXT("Ultimate_wave"))) Old->SetVisibility(false);
	}
}

void ADamFinale::ShowWave(float FootY, float High, float Lean, float Shake, float Green)
{
	const bool bShow = High > 1.f && Wave->GetStaticMesh();
	if (Wave->IsVisible() != bShow) Wave->SetVisibility(bShow);
	if (!bShow || !WaveLook) return;
	Wave->SetWorldLocation(Spot(0.f, FootY + FootShare * High, FMath::Max(Lake, 0.f) - 1.f));
	WaveLook->SetScalarParameterValue("Height", High);
	WaveLook->SetScalarParameterValue("Lean", Lean);
	WaveLook->SetScalarParameterValue("Shake", Shake);
	WaveLook->SetScalarParameterValue("Green", Green);
}

void ADamFinale::ShowFoam(float FootY, float High, float T, bool bCrest, bool bFlood)
{
	// Every tile is 24 metres wide. A higher wave has larger ones, so there are never many. The same as in breaking-wave/source/place.py.
	const float Size = FMath::Max(High / 32.f, .5f), Step = 24.f * Size, Water = FMath::Max(Lake, -1.f), Edge = Step * .5f;
	const int32 Side = FMath::CeilToInt(380.f / Step);
	const auto Ground = [&](float X, float Y)
	{
		const float G = Sea ? (Sea->GroundAt(Spot(X, Y, 0.f)) + (float)Sea->GetActorLocation().Z) * .01f : Water;
		// The floods stay on the water: they don't climb the hills beside the lake.
		return FMath::Max(Water, bFlood ? FMath::Min(G, Water + 1.5f) : G);
	};
	// Tilted sideways, up on the side that is higher. Unreal mirrors the map's Y, but not its X.
	const auto Tilted = [](FTransform At, float Up, float Along) { At.SetRotation(At.GetRotation() * FQuat(FVector::RightVector, -FMath::Atan2(Up, Along))); return At; };
	for (int32 i = -Side; i <= Side; ++i)
	{
		const float X = i * Step, Y = FootY - Bend(X), Turn = -FMath::RadiansToDegrees(FMath::Atan(2.f * X / 1e6f * 330.f)), Time = T + FMath::Abs(i) * .37f;
		const float Left = Ground(X - Edge, Y), Right = Ground(X + Edge, Y), Z = (Ground(X - Edge * .7f, Y) + Ground(X, Y) + Ground(X + Edge * .7f, Y) + Ground(X, Y + 5.f * Size)) * .25f;
		Art.Put(FName(*FString::Printf(TEXT("FoamRoll%d"), (FMath::Abs(i) * 2) % 3 + 1)), Tilted(Place(X, Y, Z, Turn, Size), bFlood ? 0.f : Right - Left, Step), "Foam_Roll", Time);
		if (!bCrest || High < 16.f) continue; // by then there is no lip left to break
		const auto Lift = [High](float At) { return .95f * High * (Swell(At) - 1.f); };
		Art.Put(i & 1 ? FName("FoamCrest2") : FName("FoamCrest1"), Tilted(Place(X, FootY + FootShare * High - Bend(X), FMath::Max(Water - 1.f, -1.f) + Lift(X), Turn, Size), Lift(X + Edge) - Lift(X - Edge), Step), "Foam_Break", Time);
	}
}
