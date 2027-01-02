#include "TidePlays.h"
#include "Engine/StaticMesh.h"
#include "FxField.h"
#include "FxStrips.h"
#include "GameFramework/Actor.h"
#include "RoundArt.h"

void FTidePlays::Setup(AActor* InOwner)
{
	if (Owner.IsValid()) return;
	Owner = InOwner;
	Props.Setup(InOwner, TEXT("props.json"), true);
	Whole.Setup(InOwner);
	Props.Each([this](FName Piece, const FString& Path) { Paths.Add(Piece, Path); });
}

void FTidePlays::Clear() { Plays.Reset(); Rays.Reset(); }
void FTidePlays::Begin() { Props.Begin(); Whole.Begin(); for (auto& S : Stills) S.Value->Pool.Begin(); }
void FTidePlays::End() { Props.End(); Whole.End(); for (auto& S : Stills) S.Value->Pool.End(); }

FTidePlays::FStill* FTidePlays::Still(FName Path)
{
	TUniquePtr<FStill>& S = Stills.FindOrAdd(Path);
	if (!S)
	{
		S = MakeUnique<FStill>();
		if (UStaticMesh* Model = Cast<UStaticMesh>(FSoftObjectPath(Path.ToString()).TryLoad())) S->Pool.Mesh = FInstancePool::Make(Owner.Get(), Model, 0, true, true, 2);
		S->Pool.Begin();
	}
	return S->Pool.Mesh ? S.Get() : nullptr;
}

bool FTidePlays::Coming(FName Piece)
{
	if (Boxes.Contains(Piece)) return false;
	const FString* Known = Paths.Find(Piece);
	if (!Known || !Owner.IsValid()) return false;
	// While it's being read it can be found already, and asking for it then would still wait for the rest of it.
	if (const UObject* Here = FSoftObjectPath(*Known).ResolveObject(); Here && !Here->HasAnyFlags(RF_NeedLoad | RF_NeedPostLoad)) return false;
	// The first time it comes from the disk in the background and is there a moment later. Waiting for it would hold up the picture.
	if (Asked.Contains(Piece)) return true;
	if (!FRoundArt::Soon(Props, Piece, *Known, Owner->GetWorld())) return false;
	Asked.Add(Piece);
	return true;
}

void FTidePlays::Ahead(TConstArrayView<const TCHAR*> Pieces)
{
	for (const TCHAR* Piece : Pieces) if (Paths.Contains(Piece)) Later.AddUnique(Piece);
}

FBox FTidePlays::BoxOf(FName Piece)
{
	if (const FBox* B = Boxes.Find(Piece)) return *B;
	const FString* Known = Paths.Find(Piece);
	const UStaticMesh* Model = Cast<UStaticMesh>(FSoftObjectPath(Known ? *Known : FMergedArt::Has(Piece) ? FString::Printf(TEXT("/Game/Art/Merged/%s.%s"), *Piece.ToString(), *Piece.ToString()) : Piece.ToString()).TryLoad());
	return Boxes.Add(Piece, Model ? Model->GetBoundingBox() : FBox(FVector(-50, -50, 0), FVector(50, 50, 100)));
}

float FTidePlays::Fit(FName Piece, float Tall, float Wide)
{
	const FVector Size = BoxOf(Piece).GetSize();
	return Wide > 0.f ? Wide / FMath::Max(float(FMath::Max(Size.X, Size.Y)), 1.f) : Tall / FMath::Max(float(Size.Z), 1.f);
}

void FTidePlays::Put(FName Piece, const FVector& Foot, float Yaw, float Tall, FName Clip, float Time, FPropMemo* Memo, const FVector& Stretch, float Wide)
{
	if (Coming(Piece)) return;
	const FTransform At(FPropArt::Facing(Yaw), Foot, Stretch * Fit(Piece, Tall, Wide));
	if (Paths.Contains(Piece)) Props.Put(Piece, At, Clip, Time, Memo);
	else if (FMergedArt::Has(Piece)) { FMergedPlay Play; Play.Clip = Clip; Play.Time = Time; Whole.Put(Piece, At, Play); }
	else if (FStill* S = Still(Piece)) S->Pool.Add(At);
}

void FTidePlays::PutIn(FName Piece, const FVector& Middle, float Yaw, float Longest, FName Clip, float Time)
{
	if (Coming(Piece)) return;
	const FBox Box = BoxOf(Piece);
	const double Size = Longest / FMath::Max(Box.GetSize().GetMax(), 1.);
	Put(Piece, Middle - FPropArt::Facing(Yaw).RotateVector(Box.GetCenter() * Size), Yaw, float(Box.GetSize().Z * Size), Clip, Time);
}

void FTidePlays::Draw(AFxField& Fx, float Dt, float Share, float Clock)
{
	if (Next.IsNone() || !Coming(Next)) Next = Later.IsEmpty() ? FName() : Later.Pop(EAllowShrinking::No);
	TArray<TPair<TFunction<void(const FVector&)>, FVector>> Landed;
	for (int32 i = Plays.Num() - 1; i >= 0; --i)
	{
		FTidePlay& P = Plays[i];
		P.Time += Dt;
		const float T = P.Time - P.Wait;
		if (T < 0.f) continue;
		if (T >= P.Flight + P.Stay && (P.bLanded || !P.Lands)) { Plays.RemoveAtSwap(i, EAllowShrinking::No); continue; }
		const bool bThere = T >= P.Flight;
		if (bThere && !P.bLanded) { P.bLanded = true; if (P.Lands) Landed.Emplace(P.Lands, P.To); }
		const float A = P.Flight > 0.f ? FMath::Min(T / P.Flight, 1.f) : 1.f, After = T - P.Flight;
		const FVector Way = P.To - P.From, Where = FMath::Lerp(P.From, P.To, double(A)) + FVector(0, 0, P.High * 4.f * A * (1.f - A));
		// It pops up, squashes where it lands, and shrinks away.
		float Big = FMath::Min(T / .1f, 1.f) * (P.Stay > 0.f ? FMath::Clamp((P.Stay - After) / .18f, 0.f, 1.f) : 1.f);
		const float Squash = bThere && P.Flight > 0.f ? FMath::Exp(-After * 9.f) * FMath::Cos(After * 26.f) * .3f : 0.f;
		if (Big <= .01f || Coming(P.Piece)) continue;
		Big *= Share;
		const float Yaw = P.Yaw.IsSet() ? *P.Yaw : float(FMath::RadiansToDegrees(FMath::Atan2(Way.Y, Way.X)));
		const FVector Size = FVector(1.f + .6f * Squash, 1.f + .6f * Squash, 1.f - Squash) * (Big * Fit(P.Piece, P.Tall, P.Wide));
		FQuat Turn = FPropArt::Facing(Yaw);
		if (P.Tumble != 0.f && !bThere)
		{
			const FVector Side = FVector::CrossProduct(FVector::UpVector, Way.GetSafeNormal2D()).GetSafeNormal();
			Turn = FQuat(Side.IsNearlyZero() ? FVector::ForwardVector : Side, FMath::DegreesToRadians(P.Tumble * T)) * Turn;
		}
		const FTransform At(Turn, Where, Size);
		const bool bThen = bThere && !P.Then.IsNone();
		if (Paths.Contains(P.Piece)) Props.Put(P.Piece, At, bThen ? P.Then : P.Clip, (bThen ? After : T) * P.Speed, &P.Memo);
		else if (FMergedArt::Has(P.Piece)) { FMergedPlay Play; Play.Clip = bThen ? P.Then : P.Clip; Play.Time = (bThen ? After : T) * P.Speed; Whole.Put(P.Piece, At, Play); }
		else if (FStill* S = Still(P.Piece)) S->Pool.Add(At);
		if (!P.Trail.IsNone() && !bThere && Dt > 0.f && Owner.IsValid())
			for (P.Dust += Dt * 26.f; P.Dust >= 1.f; P.Dust -= 1.f) AFxStrips::Play(Owner.Get(), FStrip(P.Trail, Where, P.TrailSize, P.TrailPaint).Lasting(.3f));
	}
	for (int32 i = Rays.Num() - 1; i >= 0; --i)
	{
		FTideRay& R = Rays[i];
		R.Time += Dt;
		const float T = R.Time - R.Wait;
		if (T < 0.f) continue;
		if (T >= R.Lasts) { Rays.RemoveAtSwap(i, EAllowShrinking::No); continue; }
		const float On = 1.f - .7f * T / R.Lasts, Width = R.Width * On * Share;
		if (R.bBolt)
		{
			// The same lightning as in a round, and a thin core that is bright enough from far above.
			AFxStrips::Line(Owner.Get(), FStrip("Bolt_Link", R.From, Width / 26.f).Tinted(R.Color), R.To, Clock + float(i) * .37f);
			Fx.Bolt(R.From, R.To, Width * .3f, R.Color, int32(R.From.X) + int32(Clock * 30.f));
		}
		else { Fx.Beam(R.From, R.To, Width, R.Color, 2.f); Fx.Beam(R.From, R.To, Width * .4f, FLinearColor::White, 2.f); }
	}
	// Whatever that begins waits for the next picture.
	for (const auto& L : Landed) L.Key(L.Value);
}
