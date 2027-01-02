#pragma once

#include "CoreMinimal.h"

class ARoadTrip;
class UCapsuleComponent;
class UStaticMeshComponent;
class UTextRenderComponent;

/**
 * The two ways out of a land: big gates in the style of the lands they lead to, left and right ahead of the car, each with a sign and its own light.
 * Driving through one takes it. Their parts are lines of data/trip_exits.csv, in metres from the middle of the gate. The car comes from -X.
 */
class FTripExits
{
public:
	/** About 120 m ahead of the car, on level dry ground. The texts stand below the names of the lands. */
	void Open(ARoadTrip& Trip, int32 LandLeft, int32 LandRight, const FString& TextLeft = FString(), const FString& TextRight = FString());
	/** Every frame while they're open. They come along when the car drives somewhere else. */
	void Step(ARoadTrip& Trip, float Dt);
	void Close();
	bool IsOpen() const { return bOpen; }
	/** 0 once the car has gone through the left one, 1 for the right one, and -1 until then. */
	int32 Taken() const { return Chosen; }
	/** For arrows: where a gate is and which land is behind it. */
	FVector Where(int32 Side) const { return Gates[Side].At; }
	int32 LandOf(int32 Side) const { return Gates[Side].Land; }
	static FLinearColor ColorOf(int32 Side) { return Side ? FLinearColor(1.f, .62f, .05f) : FLinearColor(.05f, .85f, .8f); }

private:
	struct FPart { FString Mesh; FVector At = FVector::ZeroVector; float Yaw = 0.f, Scale = 1.f; };
	struct FGate
	{
		int32 Land = 0;
		FString Text;
		FVector At = FVector::ZeroVector;
		float Yaw = 0.f, Half = 1100.f;
		FVector Board = FVector(-100., 1100., 2000.);
		TArray<FPart> Parts;
		TArray<UStaticMeshComponent*> Meshes;
		TArray<UTextRenderComponent*> Texts;
		UStaticMeshComponent* Sign = nullptr;
		UCapsuleComponent* Posts[2] = {};
		double Was = 0.;
	};
	FGate Gates[2];
	bool bOpen = false;
	int32 Chosen = -1;
	float Age = 0.f, Behind = 0.f;
	void Place(ARoadTrip& Trip);
	void Stand(FGate& G, float Up);
};
