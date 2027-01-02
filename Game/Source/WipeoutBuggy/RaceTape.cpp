#include "RaceTape.h"

namespace
{
	FQuat Turned(const FVector& By)
	{
		const double A = By.Size();
		return A > 1e-9 ? FQuat(By / A, A) : FQuat::Identity;
	}
	/** The shortest turn from one to the other, as an axis times an angle. */
	FVector Between(const FQuat& From, const FQuat& To)
	{
		FQuat D = To * From.Inverse();
		if (D.W < 0.) D = FQuat(-D.X, -D.Y, -D.Z, -D.W);
		const FVector Axis(D.X, D.Y, D.Z);
		const double S = Axis.Size();
		return S > 1e-9 ? Axis / S * (2. * FMath::Atan2(S, D.W)) : FVector::ZeroVector;
	}
}

void FRaceTape::Record(double T, const Chaos::FRigidBodyHandle_Internal& Body)
{
	FStep& S = Past[Count % Most];
	S.Is.T = T; S.Is.X = Body.GetX(); S.Is.R = Body.GetR(); S.Is.V = Body.GetV(); S.Is.W = Body.GetW();
	S.AddX = AddX; S.AddV = AddV; S.AddR = AddR; S.AddW = AddW;
	if (++Count >= Most * 2) Count -= Most;
}

void FRaceTape::Aim(const FCarMoment& Truth, bool bFresh)
{
	if (Truth.T < Deaf && !bFresh) return;
	const auto Jump = [&](double Later)
	{
		JumpTo = Truth;
		Later = FMath::Clamp(Later, 0., 0.3);
		JumpTo.X += Truth.V * Later;
		JumpTo.R = Turned(Truth.W * Later) * Truth.R;
		bJump = true;
		++Jumps;
	};
	if (!Count) { Jump(0.); return; }
	const FStep& Newest = Past[(Count - 1) % Most];
	const double Later = Newest.Is.T - Truth.T;
	if (bFresh) { Jump(Later); return; }

	// What this car did at that moment. Between two steps, or a little ahead of the newest, it goes on as it went.
	int32 i = Count - 1;
	const int32 First = FMath::Max(Count - Most, 0);
	while (i > First && Past[i % Most].Is.T > Truth.T) --i;
	const FStep& S = Past[i % Most];
	const double On = FMath::Clamp(Truth.T - S.Is.T, -0.1, 0.3);
	const FVector WasX = S.Is.X + S.Is.V * On + (AddX - S.AddX), WasV = S.Is.V + (AddV - S.AddV), WasW = S.Is.W + (AddW - S.AddW);
	const FQuat WasR = Turned(AddR - S.AddR) * Turned(S.Is.W * On) * S.Is.R;

	const FVector Apart = Truth.X - WasX;
	Off = Apart.Size(); OffSum += Off; OffMost = FMath::Max(OffMost, Off); ++OffCount;
	if (Off > JumpFrom) { Jump(Later); return; }
	LeftV = Truth.V - WasV;
	LeftW = Truth.W - WasW;
	// A wrong speed has made the gap bigger since then, and goes on doing so until it's put right.
	LeftX = Apart + LeftV * (FMath::Clamp(Later, 0., 0.3) + FMath::Max(Soft, 0.f) * 0.5);
	LeftR = Between(WasR, Truth.R);
}

void FRaceTape::Correct(float Dt, Chaos::FRigidBodyHandle_Internal& Body)
{
	if (bJump)
	{
		Clear();
		Body.SetX(JumpTo.X); Body.SetR(JumpTo.R); Body.SetV(JumpTo.V); Body.SetW(JumpTo.W);
		return;
	}
	const double Part = Soft > 0.001f ? 1. - FMath::Exp(-Dt / Soft) : 1., Quick = Soft > 0.001f ? 1. - FMath::Exp(-2. * Dt / Soft) : 1.;
	const auto Take = [](FVector& Left, FVector& Added, double Share) { const FVector Now = Left * Share; Left -= Now; Added += Now; return Now; };
	if (LeftX.SizeSquared() > 1e-6) Body.SetX(Body.GetX() + Take(LeftX, AddX, Part));
	if (LeftV.SizeSquared() > 1e-4) Body.SetV(Body.GetV() + Take(LeftV, AddV, Quick));
	if (LeftW.SizeSquared() > 1e-8) Body.SetW(Body.GetW() + Take(LeftW, AddW, Quick));
	if (LeftR.SizeSquared() > 1e-10) { FQuat R = Turned(Take(LeftR, AddR, Part)) * Body.GetR(); R.Normalize(); Body.SetR(R); }
}
