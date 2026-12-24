#pragma once
#include "unreal.h"
#include <set>
#include <sstream>
#include <iomanip>
#include <cmath>

template <class T> struct TSet : std::set<T> {
    void Add(const T& v) { this->insert(v); }
    bool Contains(const T& v) const { return this->find(v) != this->end(); }
    void Reset() { this->clear(); }
};

struct USceneComponentSim : USceneComponent {};
// Allow Cast<UPrimitiveComponent>(Actor->GetRootComponent())
struct AActorSimBase : AActor {
    UPrimitiveComponent RootPrim;
    USceneComponent* GetRootComponent() const { return const_cast<UPrimitiveComponent*>(&RootPrim); }
    virtual FVector GetActorLocation() const { return FVector::ZeroVector; }
    virtual FVector GetVelocity() const { return FVector::ZeroVector; }
    virtual FVector GetActorUpVector() const { return FVector::UpVector; }
};
