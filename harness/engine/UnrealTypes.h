// The types Unreal gives, asked of the small engine and of the real one with the same words.
// UnrealTypeRows.h is the list: one row for each expression, with the type the real Unreal gives for it.
// UnrealTypes.cpp holds the small engine against it at every build, and unreal_types.py asks the real Unreal again (docs/harness.md).
//
// The letters: f float, d double, b bool, i int32, l int64, u uint32, U uint64, c uint8, v nothing,
// V FVector, W FVector2D, w FVector2f, 3 FVector3f, R FRotator, r FRotator3f, Q FQuat, q FQuat4f, T FTransform,
// C FLinearColor, K FColor, B FBox, 4 FVector4, 5 FVector4f, M FMatrix, ? another type, - Unreal doesn't compile it.
//
// The names in the rows: f d i l u U c b are numbers of the letters' types, rs a random stream, V W w v3 vectors, R a rotator, Q a quat,
// T a transform, C a colour, B B2 b2f b3f boxes, and the rest is named after what it is (UNREAL_TYPE_ARGS below).
#pragma once
#ifdef WB_HARNESS
#include "CoreMinimal.h"
#include "Engine/World.h"
#else
#include "CoreMinimal.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "GameFramework/PlayerController.h"
#include "Components/PrimitiveComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/GameViewportClient.h"
#include "Camera/PlayerCameraManager.h"
#include "Camera/CameraComponent.h"
#include "Animation/AnimSequenceBase.h"
#include "Kismet/GameplayStatics.h"
#include "Math/RandomStream.h"
#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "Misc/App.h"
#include "TimerManager.h"
#include "UnrealClient.h"
#include "HAL/IConsoleManager.h"
#include "Layout/Geometry.h"
#include "Layout/Margin.h"
#include "Layout/SlateRect.h"
#include "Input/Events.h"
#include "Fonts/FontMeasure.h"
#include "Fonts/SlateFontInfo.h"
#include "Widgets/SWidget.h"
#include "InputActionValue.h"
#include "InputCoreTypes.h"
#endif
#include <type_traits>
#ifdef WB_HARNESS
// What the small engine doesn't have at all. Unfinished or empty, so every row that asks them is simply not there.
// Whoever adds one of them to the small engine takes its line out here, and its rows start to count.
struct FRotator3f; struct FQuat4f; struct FGenericPlatformMath; struct FMatrix44f; struct FPlatformMath; struct FScaleMatrix; struct FBox3f {}; struct FPlane {}; struct FSphere {}; struct UAnimSequenceBase {};
#endif

// A row may only fail when it is used and not when it is read, so every engine name in it hangs on the function's own template argument.
template <class D, class T> struct TUnrealTypeName { using Type = T; };
#define NAME_(N) using N = typename TUnrealTypeName<Dep, ::N>::Type;
#define UNREAL_TYPE_NAMES NAME_(FMath) NAME_(FVector) NAME_(FVector2D) NAME_(FVector2f) NAME_(FVector3f) NAME_(FRotator) NAME_(FQuat) NAME_(FLinearColor) NAME_(FColor) NAME_(FPlatformTime) NAME_(FApp) NAME_(UGameplayStatics) NAME_(FCString) NAME_(FDateTime) NAME_(FTimespan) \
	NAME_(FIntPoint) NAME_(FMatrix) NAME_(FCollisionShape) NAME_(FGenericPlatformMath) NAME_(FPlatformMath) NAME_(FVector4) NAME_(FVector4f) NAME_(FBoxSphereBounds) NAME_(FTransform3f) NAME_(FRotator3f) NAME_(FQuat4f) NAME_(FMatrix44f) NAME_(FRotationMatrix) NAME_(FScaleMatrix) NAME_(FMargin)

template <class T> constexpr int UnrealTypeLetter()
{
	using U = std::remove_cv_t<std::remove_reference_t<T>>;
	return std::is_same_v<U, float> ? 'f' : std::is_same_v<U, double> ? 'd' : std::is_same_v<U, bool> ? 'b' : std::is_same_v<U, int32> ? 'i' : std::is_same_v<U, int64> ? 'l'
		: std::is_same_v<U, uint32> ? 'u' : std::is_same_v<U, uint64> ? 'U' : std::is_same_v<U, uint8> ? 'c' : std::is_void_v<U> ? 'v'
		: std::is_same_v<U, FVector> ? 'V' : std::is_same_v<U, FVector2D> ? 'W' : std::is_same_v<U, FVector2f> ? 'w' : std::is_same_v<U, FVector3f> ? '3'
		: std::is_same_v<U, FRotator> ? 'R' : std::is_same_v<U, FRotator3f> ? 'r' : std::is_same_v<U, FQuat> ? 'Q' : std::is_same_v<U, FQuat4f> ? 'q'
		: std::is_same_v<U, FTransform> ? 'T' : std::is_same_v<U, FLinearColor> ? 'C' : std::is_same_v<U, FColor> ? 'K' : std::is_same_v<U, FBox> ? 'B'
		: std::is_same_v<U, FVector4> ? '4' : std::is_same_v<U, FVector4f> ? '5' : std::is_same_v<U, FMatrix> ? 'M' : '?';
}

// Something of a type, never run: only its type is asked.
template <class T> T& Fake() { alignas(T) static char Room[sizeof(T)]; return *reinterpret_cast<T*>(Room); }

#define UNREAL_TYPE_ARGS Dep*, auto f, auto d, auto i, auto l, auto u, auto U, auto c, auto b, auto& rs, auto& V, auto& W, auto& w, auto& v3, auto& R, auto& Q, auto& T, auto& C, auto& B, auto& B2, auto& b2f, auto& b3f, \
	auto* world, auto* actor, auto* comp, auto* prim, auto& hit, auto& S, auto& json, auto& jval, auto* timers, auto& th, auto& sphere, auto& plane, auto& ip, auto& iv, \
	auto& G, auto& pe, auto& ae, auto& fm, auto& font, auto* vp, auto* pc, auto* gvc, auto* anim, auto& rect, auto* sw, auto& iav, auto& key, auto& arr, auto& map, auto& set, auto* ism, auto* sm, auto* cam, auto* camc, auto* cvar, auto& margin
#define UNREAL_TYPE_CALL(Fn) Fn((int*)nullptr, 1.f, 1.0, int32(1), int64(1), uint32(1), uint64(1), uint8(1), true, Fake<FRandomStream>(), Fake<FVector>(), Fake<FVector2D>(), Fake<FVector2f>(), Fake<FVector3f>(), Fake<FRotator>(), Fake<FQuat>(), Fake<FTransform>(), \
	Fake<FLinearColor>(), Fake<FBox>(), Fake<FBox2D>(), Fake<FBox2f>(), Fake<FBox3f>(), (UWorld*)nullptr, (AActor*)nullptr, (USceneComponent*)nullptr, (UPrimitiveComponent*)nullptr, Fake<FHitResult>(), Fake<FString>(), \
	Fake<TSharedPtr<FJsonObject>>(), Fake<TSharedPtr<FJsonValue>>(), (FTimerManager*)nullptr, Fake<FTimerHandle>(), Fake<FSphere>(), Fake<FPlane>(), Fake<FIntPoint>(), Fake<FIntVector>(), \
	Fake<FGeometry>(), Fake<FPointerEvent>(), Fake<FAnalogInputEvent>(), Fake<TSharedRef<FSlateFontMeasure>>(), Fake<FSlateFontInfo>(), (FViewport*)nullptr, (APlayerController*)nullptr, (UGameViewportClient*)nullptr, \
	(UAnimSequenceBase*)nullptr, Fake<FSlateRect>(), (SWidget*)nullptr, Fake<FInputActionValue>(), Fake<FKey>(), Fake<TArray<int32>>(), Fake<TMap<int32, float>>(), Fake<TSet<int32>>(), \
	(UInstancedStaticMeshComponent*)nullptr, (UStaticMesh*)nullptr, (APlayerCameraManager*)nullptr, (UCameraComponent*)nullptr, (IConsoleVariable*)nullptr, Fake<FMargin>())
