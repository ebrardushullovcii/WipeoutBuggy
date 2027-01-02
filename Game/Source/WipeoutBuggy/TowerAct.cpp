#include "TowerAct.h"
#include "PhoneCpu.h"
#include "MapTrick.h"
#include "Camera/PlayerCameraManager.h"
#include "RoundGame.h"
#include "TowerActor.h"
#include "TowerArt.h"

TSharedPtr<FTowerAct> MakeKicker(ATowerActor& Tower);
TSharedPtr<FTowerAct> MakePhony(ATowerActor& Tower);
TSharedPtr<FTowerAct> MakeGurgle(ATowerActor& Tower);
TSharedPtr<FTowerAct> MakeGlare(ATowerActor& Tower);
TSharedPtr<FTowerAct> MakeWhistler(ATowerActor& Tower);
TSharedPtr<FTowerAct> MakeMax(ATowerActor& Tower);
TSharedPtr<FTowerAct> MakeOuch(ATowerActor& Tower);
TSharedPtr<FTowerAct> MakeSublet(ATowerActor& Tower);
TSharedPtr<FTowerAct> MakeTopps(ATowerActor& Tower);
TSharedPtr<FTowerAct> MakeNorbert(ATowerActor& Tower);
TSharedPtr<FTowerAct> MakeClam(ATowerActor& Tower);
TSharedPtr<FTowerAct> MakeMerged(ATowerActor& Tower);

TSharedPtr<FTowerAct> FTowerAct::For(ATowerActor& Tower)
{
	if (Tower.Info->Name == "RampTower") return MakeKicker(Tower);
	if (Tower.Info->Name == "Decoy") return MakePhony(Tower);
	if (Tower.Info->Name == "Whirlpool") return MakeGurgle(Tower);
	if (Tower.Info->Name == "Lighthouse") return MakeGlare(Tower);
	if (Tower.Info->Name == "LifeguardPost") return MakeWhistler(Tower);
	if (Tower.Info->Name == "MaxVolume") return MakeMax(Tower);
	if (Tower.Info->Name == "UrchinNursery") return MakeOuch(Tower);
	if (Tower.Info->Name == "HermitCrab") return MakeSublet(Tower);
	if (Tower.Info->Name == "ShirtCannon") return MakeTopps(Tower);
	if (Tower.Info->Name == "Signpost") return MakeNorbert(Tower);
	if (Tower.Info->Name == "Bank") return MakeClam(Tower);
	return MakeMerged(Tower); // nothing for all the others
}

FTowerAct::FTowerAct(ATowerActor& InTower) : T(InTower), R(*InTower.Game()), C(InTower.Game()->Crowd()), Moves(FTowerMoves::Of(InTower.Info->Name))
{
	for (const ATowerActor::FPiece& P : T.Pieces) { Names.Add(P.Name, Base.Num()); Base.Add(FTransform(P.Rest, P.Pivot, P.Size)); }
	Pose = Last = Base;
	Shown.Init(false, Base.Num()); Seen.Init(true, Base.Num()); TierSeen.Init(false, Base.Num()); Needed.Init(false, Base.Num());
}

FDamageFrom FTowerAct::Me() const { return { T.Index, NAME_None }; }

void FTowerAct::SetTiers(int32 InA, int32 InB)
{
	A = InA; B = InB;
	const uint64 TierBit = (A >= 0 && A <= 6 && B >= 0 && B <= 6) ? (1ULL << (A * 7 + B)) : 0ULL;
	for (int32 i = 0; i < T.Pieces.Num(); ++i)
	{
		TierSeen[i] = (T.Pieces[i].WhenMask & TierBit) != 0ULL;
		Seen[i] = TierSeen[i];
		T.Pieces[i].bTierSeen = TierSeen[i];
		T.Pieces[i].bSeen = TierSeen[i];
		if (!T.IsInstanced() && T.Pieces[i].Part) T.Pieces[i].Part->SetVisibility(Seen[i], false);
	}
	TiersChanged();
	if (T.IsInstanced()) T.SyncTierVisuals();
}

// ---------------------------------------------------------------- moves

void FTowerAct::Play(FName Name, float Speed, float EaseIn)
{
	const FTowerMove* M = Moves ? Moves->Find(Name) : nullptr;
	if (!M) return;
	StopMove(Name);
	Plays.Add({ Name, M, Speed < 0.f ? M->Seconds : 0.f, Speed, EaseIn });
}

void FTowerAct::Loop(FName Name)
{
	if (LoopName == Name) return;
	LoopName = Name;
	LoopWas = LoopMove; LoopWasTime = LoopTime; LoopFade = 0.f; LoopTime = 0.f;
	LoopMove = Moves ? Moves->Find(Name) : nullptr;
}

float FTowerAct::Playing(FName Name) const
{
	const FPlay* P = Plays.FindByPredicate([Name](const FPlay& X) { return X.Name == Name; });
	return P ? P->Time : -1.f;
}

const FTowerAct::FMoveBind& FTowerAct::BindOf(const FTowerMove& M)
{
	if (const FMoveBind* Found = MoveBinds.Find(&M)) return *Found;
	FMoveBind& Bind = MoveBinds.Add(&M);
	Bind.Tracks.Reserve(M.Parts.Num());
	for (const TPair<FName, FMoveTrack>& K : M.Parts)
		if (const int32 PieceIdx = Piece(K.Key); PieceIdx != INDEX_NONE) Bind.Tracks.Add({ PieceIdx, &K.Value });
	Bind.Shows.Reserve(M.Show.Num());
	for (const TPair<FName, TArray<TPair<float, int8>>>& K : M.Show)
		if (const int32 PieceIdx = Piece(K.Key); PieceIdx != INDEX_NONE) Bind.Shows.Add({ PieceIdx, &K.Value });
	return Bind;
}

void FTowerAct::Lay(const FTowerMove& M, float Time, float Weight)
{
	const FMoveBind& Bind = BindOf(M);
	const float Frame = Time * Moves->Fps;
	for (const TPair<int32, const FMoveTrack*>& TrackPair : Bind.Tracks) TrackPair.Value->Into(Pose[TrackPair.Key], Frame, Weight);
	if (Weight < 0.5f) return;
	for (const TPair<int32, const TArray<TPair<float, int8>>*>& ShowPair : Bind.Shows)
	{
		int8 Is = 0;
		for (const TPair<float, int8>& At : *ShowPair.Value) if (Time >= At.Key) Is = At.Value;
		if (Is) Shown[ShowPair.Key] = Is > 0;
	}
}

void FTowerAct::Animate(float Dt, const FTowerView* View)
{
	if (LoopMove) LoopTime = FMath::Fmod(LoopTime + Dt * LoopPace, LoopMove->Seconds);
	LoopFade = FMath::Min(LoopFade + Dt * 4.f, 1.f);
	TArray<TPair<FName, FName>> Happened;
	for (int32 i = 0; i < Plays.Num(); ++i)
	{
		FPlay& P = Plays[i];
		const float Was = P.bNew ? -1.f : P.Time;
		P.bNew = false;
		P.Time += Dt * P.Speed;
		if (P.Speed > 0.f) for (const TPair<FName, float>& E : P.Move->Events) if (Was < E.Value && P.Time >= E.Value) Happened.Add({ P.Name, E.Key });
	}
	for (const TPair<FName, FName>& E : Happened) OnEvent(E.Key, E.Value);
	Plays.RemoveAll([](const FPlay& P) { return P.Speed > 0.f ? P.Time >= P.Move->Seconds && !P.Move->bHold : P.Time <= 0.f; });

	// From far away or behind the camera nobody sees every frame.
	Skipped += Dt;
	ETowerStep StepMode = ETowerStep::StepNear;
	if (View && View->bHasCam)
	{
		ViewEye = View->CamLoc;
		bHasViewEye = true;
		double DistCm = 0.0;
		const bool bKeep = KeepShapeWhenOffscreen();
		const bool bThrottleKeep = bKeep && ThrottleKeepOffscreen();
		const bool bForce = T.IsSquashing() || T.IsVisualDirty() || (bKeep && !bThrottleKeep);
		// Coalesce same-type towers onto one stagger phase on phone so shared FTowerArt pools upload once per stride instead of 1 instance/frame.
		const uint32 StaggerId = (FPhoneCpu::Instances() && T.Info) ? GetTypeHash(T.Info->Name) : uint32(FMath::Max(T.Index, 0));
		StepMode = View->Evaluate(T.GetActorLocation() + FVector(0.0, 0.0, 900.0), CullRadiusCm(), FTowerArt::bThrottleFar, bForce, bWasCulled, DistCm, StaggerId, bThrottleKeep);
		if (StepMode == ETowerStep::Skip)
		{
			OffscreenShape(Dt);
			return;
		}
		if (T.IsInstanced()) T.UpdateLodFromDistance(DistCm, View->LodDistScale);
	}
	else if (const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(&T, 0))
	{
		ViewEye = Cam->GetCameraLocation();
		bHasViewEye = true;
		const double Far = FVector::Dist(ViewEye, T.GetActorLocation());
		if (T.IsInstanced()) T.UpdateLodFromDistance(Far);
		if (FTowerArt::bThrottleFar && !T.IsSquashing() && !T.IsVisualDirty() && !KeepShapeWhenOffscreen() && Skipped < (Far > 16000. ? 0.1f : Far > 8000. ? 0.045f : 0.f))
		{
			OffscreenShape(Dt);
			return;
		}
	}
	const float Step = Skipped; Skipped = 0.f;
	Pose = Base;
	Shown = TierSeen;
	if (LoopWas && LoopFade < 1.f) Lay(*LoopWas, LoopWasTime, 1.f);
	if (LoopMove) Lay(*LoopMove, LoopTime, LoopWas ? LoopFade : 1.f);
	for (const FPlay& P : Plays)
	{
		const float In = P.Ease > 0.f ? P.Time / P.Ease : 1.f, Out = P.Move->bHold ? 1.f : (P.Move->Seconds - P.Time) / 0.15f;
		Lay(*P.Move, P.Time, FMath::Clamp(FMath::Min(P.Speed < 0.f ? 1.f : In, Out), 0.f, 1.f));
	}
	Shape(Step);
	if (Pose.IsEmpty()) return;
	if (T.IsInstanced())
	{
		T.ApplyActPoses(Pose, Shown, Needed, StepMode == ETowerStep::StepNear && !T.IsSquashing());
		return;
	}
	// Only parts that show, or carry one that does, have to move.
	Needed = Shown;
	for (int32 i = Needed.Num() - 1; i >= 0; --i) if (Needed[i] && T.Pieces[i].Parent != INDEX_NONE) Needed[T.Pieces[i].Parent] = true;
	for (int32 i = 0; i < Pose.Num(); ++i)
	{
		if (T.Pieces[i].Part->GetVisibleFlag() != Shown[i]) { Seen[i] = Shown[i]; T.Pieces[i].bSeen = Shown[i]; T.Pieces[i].Part->SetVisibility(Shown[i], false); }
		if (!Needed[i] || Pose[i].Equals(T.Pieces[i].LocalPose, 0.0005)) continue;
		Last[i] = Pose[i];
		T.Pieces[i].LocalPose = Pose[i];
		T.Pieces[i].LocalPose = Pose[i];
		T.Pieces[i].Part->SetRelativeTransform(Pose[i]);
	}
}

// ---------------------------------------------------------------- help for all characters

FVector FTowerAct::Spot(FName Name) const { const int32 I = Piece(Name); return I == INDEX_NONE ? T.GetActorLocation() + FVector(0, 0, 1000) : T.PieceWorldTransform(I).GetLocation(); }

FVector FTowerAct::RestSpot(FName Name, const FVector& LocalOffset) const
{
	const int32 I = Piece(Name);
	if (I == INDEX_NONE) return T.GetActorLocation() + FVector(0, 0, 1000);
	FTransform WorldTf = Base.IsValidIndex(I) ? Base[I] : FTransform::Identity;
	for (int32 Cur = T.Pieces[I].Parent; Cur != INDEX_NONE && Base.IsValidIndex(Cur); Cur = T.Pieces[Cur].Parent)
		WorldTf = WorldTf * Base[Cur];
	return (WorldTf * T.GetActorTransform()).TransformPosition(LocalOffset);
}

void FTowerAct::Look(FName Name, const FVector& At, float& Yaw, float& Pitch) const
{
	Yaw = Pitch = 0.f;
	const int32 I = Piece(Name);
	if (I == INDEX_NONE) return;
	const int32 ParentIdx = T.Pieces[I].Parent;
	const FTransform Up = ParentIdx != INDEX_NONE ? T.PieceWorldTransform(ParentIdx) : T.GetActorTransform();
	const FVector D = Up.InverseTransformPosition(At) - T.PieceLocalLocation(I);
	// The models face +Y in Unreal.
	Yaw = FMath::RadiansToDegrees(FMath::Atan2(-D.X, D.Y));
	Pitch = FMath::RadiansToDegrees(FMath::Atan2(D.Z, D.Size2D()));
}

UStaticMeshComponent* FTowerAct::Copy(FName Part)
{
	const int32 I = Piece(Part);
	UStaticMesh* MeshPtr = I != INDEX_NONE ? T.Pieces[I].Mesh.Get() : nullptr;
	if (!MeshPtr) return nullptr;
	UStaticMeshComponent* S = NewObject<UStaticMeshComponent>(&T);
	S->SetStaticMesh(MeshPtr);
	S->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	S->SetGenerateOverlapEvents(false);
	S->SetCanEverAffectNavigation(false);
	S->SetMobility(EComponentMobility::Movable);
	S->bCastContactShadow = false;
	S->bReceivesDecals = false;
	S->bAffectDistanceFieldLighting = false;
	S->bAffectDynamicIndirectLighting = false;
	if (FTowerArt::bCleanTowerFx && FTowerArt::IsNonShadowTowerFx(MeshPtr)) S->SetCastShadow(false);
	S->SetUsingAbsoluteLocation(true); S->SetUsingAbsoluteRotation(true); S->SetUsingAbsoluteScale(true);
	S->SetupAttachment(T.GetRootComponent());
	S->SetWorldLocation(T.PieceWorldTransform(I).GetLocation());
	S->RegisterComponent();
	T.Keep(S);
	return S;
}

void FTowerAct::Ignite(FSurfer& S, float PerSecond, float Seconds)
{
	const double At = C->Clock();
	if (!C->IsFoe(S) || (At < S.BurnUntil && S.Burn > PerSecond)) return;
	S.Burn = PerSecond; S.BurnUntil = At + Seconds; S.BurnBy = T.Index;
}

bool FTowerAct::Cluster(const FVector2f& From, float Within, float Radius, int32 Tries, FVector& Out, const TArray<FVector>& Not) const
{
	TArray<FSurfer*> All = C->Gather(From, Within);
	All.RemoveAll([&](const FSurfer* S) { return C->InAir(*S) || C->Special.Hides(*S) || Not.ContainsByPredicate([&](const FVector& N) { return FVector::Dist2D(N, S->Pos) < Radius * 1.5f; }); });
	int32 Most = 0;
	for (int32 i = 0; i < Tries && All.Num(); ++i)
	{
		const FSurfer* S = All[T.Dice.RandHelper(All.Num())];
		int32 N = 0; C->Near(S->Flat(), Radius, [&N](FSurfer&) { ++N; });
		if (N > Most) { Most = N; Out = S->Pos; }
	}
	return Most > 0;
}

// ---------------------------------------------------------------- places

namespace TowerFit
{
	/** The height of the ground, below roofs and leaves. */
	static bool Floor(const UWorld* W, const FVector& At, float& Z)
	{
		FHitResult Hit;
		if (!W->LineTraceSingleByObjectType(Hit, FVector(At.X, At.Y, At.Z + 260.f), FVector(At.X, At.Y, At.Z - 900.f), FCollisionObjectQueryParams(ECC_WorldStatic), FCollisionQueryParams(SCENE_QUERY_STAT(TowerFloor), true))) return false;
		Z = Hit.ImpactPoint.Z;
		return true;
	}

	static bool MeasureLevel(const UWorld* W, const FVector& Where, float Yaw, float& Low)
	{
		const FTransform At(FRotator(0, Yaw, 0), Where);
		float Z, High = -1e9f, Top = -1e9f, Bottom = 1e9f; Low = 1e9f;
		for (const float Y : { -700.f, 700.f }) for (const float X : { -350.f, 0.f, 350.f })
		{
			if (!Floor(W, At.TransformPosition(FVector(X, Y, 0)), Z)) return false;
			Low = FMath::Min(Low, Z); High = FMath::Max(High, Z);
		}
		for (const float Y : { -420.f, 0.f, 420.f }) for (const float X : { -520.f, 0.f, 520.f })
		{
			if (!Floor(W, At.TransformPosition(FVector(X, Y, 0)), Z)) return false;
			Top = FMath::Max(Top, Z); Bottom = FMath::Min(Bottom, Z);
		}
		// Her base goes 80 cm into the ground.
		return High - Low < 45.f && Top - Low < 60.f && Low - Bottom < 70.f;
	}

	/** Level enough for the ramp when it is turned this way? Low is the lower end, where the ramp has to start so that no step is left.
	 * That takes 15 traces, and the ground never changes. So every place is measured once, also while somebody points around with the ramp in hand: FBuildRules keeps her on half metres. */
	static bool Level(const UWorld* W, const FVector& Where, float Yaw, float& Low)
	{
		static TWeakObjectPtr<const UWorld> On;
		static TMap<TPair<FIntVector, int32>, TPair<bool, float>> Known;
		if (On.Get() != W || Known.Num() > 8000) { On = W; Known.Reset(); }
		const TPair<FIntVector, int32> Key(FIntVector(FMath::RoundToInt(Where.X), FMath::RoundToInt(Where.Y), FMath::RoundToInt(Where.Z)), FMath::RoundToInt(FRotator::ClampAxis(Yaw)));
		if (const TPair<bool, float>* Is = Known.Find(Key)) { Low = Is->Value; return Is->Key; }
		const bool bIs = MeasureLevel(W, Where, Yaw, Low);
		Known.Add(Key, TPair<bool, float>(bIs, Low));
		return bIs;
	}

	/** How many steps of 3 m a car can come from this side, up to 9. */
	static int32 Runway(const UWorld* W, const FVector& Where, const FVector& Way)
	{
		FVector At = Where;
		int32 Free = 0;
		for (; Free < 9; ++Free)
		{
			const FVector P = Where + Way * (850. + Free * 300.);
			float Z;
			if (!Floor(W, FVector(P.X, P.Y, At.Z), Z) || FMath::Abs(Z - At.Z) > 140.f) break;
			At = FVector(P.X, P.Y, Z);
			if (W->OverlapAnyTestByChannel(At + FVector(0, 0, 135), Way.ToOrientationQuat(), ECC_Vehicle, FCollisionShape::MakeBox(FVector(140, 185, 45)), FCollisionQueryParams(SCENE_QUERY_STAT(TowerRunway), false))) break;
		}
		return Free;
	}

	/** Away from the squares there are trees and rocks. The rules look at 8 x 8 metres, and the ramp is bigger than that. */
	static bool Clear(const ARoundGame& Round, const FTowerSite& S, float Yaw)
	{
		if (!S.bAdded || !Round.Crowd() || !Round.Crowd()->Grid.IsLoaded()) return true;
		const FTransform At(FRotator(0, Yaw, 0), S.Where);
		for (int32 Y = -8; Y <= 8; ++Y) for (int32 X = -5; X <= 5; ++X)
		{
			const FVector P = At.TransformPosition(FVector(X * 100., Y * 100., 0));
			if (!Round.Crowd()->Grid.CanWalk(FVector2f(P.X, P.Y))) return false;
		}
		return true;
	}

	bool Fits(const ARoundGame& Round, const FTowerSite& S, FName Type)
	{
		// This also covers robots, towed towers and free sites vacated after loading an old round.
		if (FMapTrick::NoBuildFor(FVector2f(S.Where.X, S.Where.Y), Type, S.Yaw)) return false;
		if (Type != "RampTower") return true;
		float Low;
		for (int32 i = 0; i < 2; ++i) if (Level(Round.GetWorld(), S.Where, S.Yaw + 90.f * i, Low) && Clear(Round, S, S.Yaw + 90.f * i)) return true;
		return false;
	}

	FTransform Stand(const ARoundGame& Round, const FTowerSite& S, FName Type)
	{
		FTransform Out(FRotator(0, S.Yaw, 0), S.Where);
		if (!LooksAround(Type)) return Out; // both have a way through
		const UWorld* W = Round.GetWorld();
		// She looks at the closest road, because that's where she kicks.
		FVector Road = FVector::ForwardVector; float Near = 1e9f;
		for (int32 r = 0; r < S.Near.Num(); ++r) if (S.Near[r].X < Near) { Near = S.Near[r].X; const FVector2f P = Round.Map().Roads[r].At(S.Near[r].Y); Road = (FVector(P.X, P.Y, S.Where.Z) - S.Where).GetSafeNormal2D(); }
		float Best = -1e9f;
		for (int32 i = 0; i < 2; ++i)
		{
			float Yaw = S.Yaw + 90.f * i, Low;
			FVector Way = FRotator(0, Yaw + 90.f, 0).Vector(); // her front is +Y
			if ((Way | Road) < 0.) { Yaw += 180.f; Way = -Way; }
			const bool bLevel = Level(W, S.Where, Yaw, Low) && Clear(Round, S, Yaw);
			const int32 Front = Runway(W, S.Where, Way), Back = Runway(W, S.Where, -Way);
			float Score = Front + Back + FMath::Min(Front, Back) + (bLevel ? 100.f : 0.f) + 4.f * float(Way | Road);
			// A linked square in the way will have a tower sooner or later.
			for (const FTowerSite& O : Round.Map().Sites) if (&O != &S && FVector::Dist2D(O.Where, S.Where) < 2600. && FMath::Abs(float((O.Where - S.Where).GetSafeNormal2D() | Way)) > 0.8f) Score -= 9.f;
			if (Score > Best) { Best = Score; Out = FTransform(FRotator(0, Yaw, 0), FVector(S.Where.X, S.Where.Y, bLevel ? Low : S.Where.Z)); }
		}
		return Out;
	}

	void Room(const ARoundGame& Round, int32 Site, FName Type, int32& Front, int32& Back)
	{
		const FTransform At = Stand(Round, Round.Map().Sites[Site], Type);
		const FVector Way = At.GetRotation().GetRightVector();
		Front = Runway(Round.GetWorld(), Round.Map().Sites[Site].Where, Way); Back = Runway(Round.GetWorld(), Round.Map().Sites[Site].Where, -Way);
	}
}
