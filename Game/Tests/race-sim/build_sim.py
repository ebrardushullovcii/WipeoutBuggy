import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
GAME = os.path.join(REPO, 'Game', 'Source', 'WipeoutBuggy')
SIM_DRIVE = os.path.join(REPO, 'sim', 'drive')
OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(REPO, 'work', 'race-sim')
INC = os.path.join(OUT, 'sim_inc')


def put(rel, text):
    p = os.path.join(INC, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if not os.path.exists(p) or open(p).read() != text:
        open(p, 'w').write(text)


shim = '#pragma once\n#include "unreal.h"\n#include "sim_extra.h"\n'
for f in (
    'CoreMinimal.h',
    'UObject/Object.h',
    'GameFramework/Actor.h',
    'Components/SceneComponent.h',
    'Components/PrimitiveComponent.h',
    'PhysicsProxy/SingleParticlePhysicsProxy.h',
    'Engine/World.h',
    'PhysicalMaterials/PhysicalMaterial.h',
    'BuggyTuning.generated.h',
    'RaceTrack.generated.h',
    'RaceDirector.generated.h',
):
    put(f, shim)

put('BuggyPawn.h', '''#pragma once
#include "CoreMinimal.h"
#include "BuggySim.h"
class ABuggyPawn : public AActor {
public:
    virtual const FBuggyState& GetState() const = 0;
    virtual void PlaceAt(const FVector& Where, const FVector& Heading, float Speed) = 0;
    virtual void Knock(const FVector& Push, float SpinSeconds, float Side) = 0;
    virtual void AddBoost(float Amount) = 0;
    virtual USceneComponent* GetRootComponent() const = 0;
};
''')

put('RaceRival.h', '''#pragma once
#include "CoreMinimal.h"
#include "BuggySim.h"
class ARaceRival : public AActor {
public:
    virtual const FBuggyState& GetState() const = 0;
    virtual void PlaceAt(const FVector& Where, const FVector& Heading, float Speed) = 0;
    virtual void Knock(const FVector& Push, float SpinSeconds, float Side) = 0;
    virtual void AddBoost(float Amount) = 0;
};
''')

put('RaceDirector.h', '''#pragma once
#include "CoreMinimal.h"
#include "RaceBrain.h"
class ARaceDirector : public AActor {
public:
    static inline float RivalSpeed = 1.f, RivalFight = 1.f, RivalMistakes = 1.f, BoxWait = 1.f;
    static inline bool bRivalBackOut = true;
    static inline float BackOutSeconds = 0.7f, StuckSeconds = 3.f;
    static inline int32 RivalCount = 7;
    static inline bool bBrakes = true;

    ARaceTrack* Track = nullptr;
    TArray<FRacer> Racers;
    float Clock = 0.f;

    const ARaceTrack* GetTrack() const { return Track; }
    const TArray<FRacer>& GetRacers() const { return Racers; }
    float GetClock() const { return Clock; }
    virtual int32 BoxAhead(float From, float To, float Lane, float& OutS) const = 0;
    virtual float BoxLane(int32 Box) const = 0;
    virtual int32 PlateAhead(float S, float Reach) const = 0;
    float PlateLane(int32 Bridge) const { return Bridge % 2 ? -4.2f : 4.2f; }
    virtual int32 CountBehind(const FRacer& Me, float Near, float Far, bool& bPlayer) const = 0;
    virtual float BananaAhead(const FRacer& Me, float Near, float Far) const = 0;
    virtual bool WorthUsing(const FRacer& Me) const = 0;
};
''')

put('sim_headers.h', '''#pragma once
#include "CoreMinimal.h"
#include "BuggySim.h"
#include "RaceTrack.h"
#include "RaceDirector.h"
#include "BuggyPawn.h"
#include "RaceRival.h"
''')

# Copy game files into sim_inc so local #include "..." resolves our shims (BuggyPawn.h, RaceRival.h, RaceDirector.h)
for f in ('BuggySim.h', 'BuggySim.cpp', 'BuggyTuning.h', 'BossForces.h', 'RaceData.h', 'RaceTrack.h', 'RaceTrack.cpp', 'RaceBrain.h', 'RaceBrain.cpp', 'RaceHunt.h', 'RaceHunt.cpp'):
    put(f, open(os.path.join(GAME, f), encoding='utf-8-sig').read())

# Copy unreal.h into sim_inc with IsZero() added to FVector
unreal_txt = open(os.path.join(SIM_DRIVE, 'unreal.h'), encoding='utf-8-sig').read()
unreal_txt = unreal_txt.replace(
    'double Size2D() const { return std::hypot(X, Y); }',
    'double Size2D() const { return std::hypot(X, Y); }\n\tbool IsZero() const { return X == 0 && Y == 0 && Z == 0; }'
)
put('unreal.h', unreal_txt)

os.makedirs(OUT, exist_ok=True)
binary = os.path.join(OUT, 'race_sim')
cmd = ['clang++', '-std=c++20', '-O3', '-w', '-pthread', '-I', INC, '-I', HERE, '-I', SIM_DRIVE, os.path.join(HERE, 'race_sim.cpp'), '-o', binary]
print('Compiling:', ' '.join(cmd))
subprocess.run(cmd, check=True)
print('Built:', binary)
