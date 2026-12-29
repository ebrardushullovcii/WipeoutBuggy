#include "WeaponAct.h"
#include "BuggyPawn.h"
#include "FxField.h"
#include "RoundGame.h"
#include "TunePanel.h"
#include "WeaponTrick.h"

int32 FWeaponAct::Level() const { return Arms->Load.WeaponLevel(Weapon); }
bool FWeaponAct::IsEvolved() const { return Arms->Load.IsEvolved(Weapon); }
FShot FWeaponAct::Shot() const { return Arms->MakeShot(Weapon); }
float FWeaponAct::RateNow() const { return Arms->RateNow(); }
float FWeaponAct::Trick(FName Stat, float Otherwise) const { return FTricks::Table(Weapon, Stat, Otherwise); }
void FWeaponAct::CountShot() const { ++Arms->Shots.FindOrAdd(Weapon); }

ARoundGame& FWeaponAct::Round() const { return *Arms->Round; }
ACrowd& FWeaponAct::Crowd() const { return *Arms->Crowd; }
AFxField& FWeaponAct::Fx() const { return *Arms->Round->Fx(); }
ABuggyPawn* FWeaponAct::Car() const { return Arms->Round->Car(); }
FRandomStream& FWeaponAct::Dice() const { return Arms->Dice; }
double FWeaponAct::Now() const { return Arms->Now(); }
float FWeaponAct::Clock() const { return Arms->ArtClock; }
FVector FWeaponAct::CarAt() const { return Arms->CarAt(); }
FVector2f FWeaponAct::CarFlat() const { return Arms->CarFlat(); }
FVector FWeaponAct::Ahead() const { return Car() ? Car()->GetActorForwardVector().GetSafeNormal2D() : FVector::ForwardVector; }
bool FWeaponAct::Airborne() const { return Arms->Airborne(); }
float FWeaponAct::DriftSeconds() const { return Arms->DriftTime; }
float FWeaponAct::Floor(const FVector2f& At, float FromZ) const { return Arms->Floor(At, FromZ); }
FQuat FWeaponAct::OnSlope(const FVector& At, float Yaw) const { return Arms->OnSlope(At, Yaw); }

FSurfer* FWeaponAct::Who(int32 Id) const { return Arms->Who(Id); }
TArray<FSurfer*> FWeaponAct::Near(const FVector2f& At, float Radius, const FShot& W) const { return Arms->Near(At, Radius, W); }
TArray<FSurfer*> FWeaponAct::Near(const FVector& At, float Radius, const FShot& W) const
{
	TArray<FSurfer*> Out = Arms->Near(FVector2f(At.X, At.Y), Radius, W);
	Out.RemoveAll([&](const FSurfer* S) { return FMath::Abs(S->Pos.Z - At.Z) > (Arms->Crowd->InAir(*S) ? 900. : 450.); });
	return Out;
}
FSurfer* FWeaponAct::Choose(const TArray<FSurfer*>& List, int32 Tries, TFunctionRef<float(const FSurfer&)> Score) const { return Arms->Choose(List, Tries, Score); }
FSurfer* FWeaponAct::Any(const TArray<FSurfer*>& List) const { return Arms->Any(List); }
int32 FWeaponAct::Around(const FVector2f& At, float Radius) const { return Arms->Around(At, Radius); }
FVector FWeaponAct::Lead(const FSurfer& S, float Seconds) const { return Arms->Lead(S, Seconds); }

void FWeaponAct::Strike(FSurfer& S, float Damage, const FShot& W, const FBlow& Blow) const { Arms->Strike(S, Damage, W, Blow); }
void FWeaponAct::Wound(FSurfer& S, float Damage, const FShot& W, const FBlow& Blow) const { Arms->Wound(S, Damage, W, Blow); }
void FWeaponAct::Flatten(FSurfer& S, float Seconds, bool bGone) const { Arms->Flatten(S, Seconds, bGone); }
// Towers and weapons share one rest timer, so nobody goes from a decoy straight into a net and back.
bool FWeaponAct::Catch(FSurfer& S, float Seconds, ESurferClip Clip, float Rest) const
{
	const float Held = FMath::Min(Seconds, 6.f), After2 = Rest < 0.f ? Arms->Round->Rule("StunRestSeconds") : Rest;
	if (!Arms->Crowd->CanFool(S) || !Arms->Crowd->Hold(S, Held, Clip)) return false;
	Arms->Crowd->Fool(S, Held, After2);
	return true;
}
void FWeaponAct::Release(FSurfer& S, const FVector& Speed) const
{
	// Whatever was left of the time to be held is no rest.
	if (S.Mood == ESurferMood::Held) S.FooledRest = FMath::Max(S.FooledRest - FMath::Max(S.HoldUntil - Now(), 0.), Now());
	Arms->Crowd->LetGo(S, Speed);
}

void FWeaponAct::Put(FName Piece, const FTransform& At, FName Clip, float Time, FPropMemo* Memo, float Fade, float Flash) const { Arms->Props.Put(Piece, At, Clip, Time, Memo, Fade, Flash); }
float FWeaponAct::ClipSeconds(FName Piece, FName Clip) const { return Arms->Props.Seconds(Piece, Clip); }
FTransform FWeaponAct::Spot(FName Piece, FName Name, FName Clip, float Time) const { return Arms->Props.Spot(Piece, Name, Clip, Time); }
void FWeaponAct::Show(FName Piece, FName Clip, const FTransform& At, float Life, float Fade, float Rate) const { Arms->Show(Piece, Clip, At, Life, Fade, Rate); }
FTransform FWeaponAct::PartPlace(bool bRight) const { return Arms->PartPlace(Weapon, bRight); }
FVector FWeaponAct::PartPoint(FName Name, const FVector& Or) const { return Arms->PartPoint(Weapon, Name, Or); }
void FWeaponAct::Shake(const FVector& From, float Power) const { Arms->Shake(From, Power); }
void FWeaponAct::Say(FName Sound, const FVector& At, float Volume, float Pitch) const { Arms->Say(Sound, At, Volume, Pitch); }
void FWeaponAct::Hum(FName Loop, const FVector& At, float Volume) const { Arms->Hum(Loop, At, Volume); }
void FWeaponAct::After(float Seconds, TFunction<void()> Do) const { Arms->After(Seconds, MoveTemp(Do)); }

static FTunePageMaker FasterTrailLines(TEXT("Weapon habits"), 44, [](FTunePage& P, UTunePanel&)
{
	P.Switch(TEXT("Flamingo uses Faster firing; Fire trail and Sunscreen use Interval and Faster firing"), "FasterTrails", [] { return FWeaponAct::bFasterTrails; }, [](bool b) { FWeaponAct::bFasterTrails = b; }).Starts(1);
	P.Switch(TEXT("Giant octopus finishes slaps before firing again"), "OctopusFinishSwat", [] { return AArsenal::bOctopusFinishSwat; }, [](bool b) { AArsenal::bOctopusFinishSwat = b; }).Starts(1);
}, FTricks::Shown);
