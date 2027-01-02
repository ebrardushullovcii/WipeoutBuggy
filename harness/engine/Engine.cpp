#include "Engine.h"
#include <algorithm>
#include <map>

// ---- objects
FNew_ GNew_; std::vector<UObject*> GAllObjects_; UEngine* GEngine = nullptr; uint32 GGameThreadTime = 0, GRenderThreadTime = 0, GRHIThreadTime = 0; static uint32 NextId = 0;
std::vector<UClass*>& AllClasses_() { static std::vector<UClass*> L; return L; }
UObjectBase_::UObjectBase_() : Class_(GNew_.Class), Outer_(GNew_.Outer), Name_(GNew_.Name), Flags_(GNew_.Flags), Id_(++NextId) { bDefault_ = (Flags_ & RF_ClassDefaultObject) || (Outer_ && Outer_->bDefault_); GNew_ = FNew_(); }
bool ObjectAlive_(const UObject* O) { return O && !O->bGarbage_; }
FString GetNameSafe(const UObject* O) { return O ? O->GetName() : FString(TEXT("None")); }
FString UObjectBase_::GetPathName(const UObject*) const { return (Outer_ ? Outer_->GetPathName() + TEXT(".") : FString()) + GetName(); }
UClass* NewClass_(const char* Name, UClass* Super, UObject* (*Make)(), const char* ConfigIni)
{
	UClass* C = new UClass(); C->CppName = Name; C->ConfigIni = ConfigIni && *ConfigIni ? FString(ConfigIni) : Super ? Super->ConfigIni : FString(); C->Super_ = Super; C->Make = Make; if (Super) { C->Line = Super->Line; C->Props = Super->Props; } C->Line.push_back(C);
	C->Name_ = FName(Name + (Name[0] == 'U' || Name[0] == 'A' ? 1 : 0)); FillProps_(C); AllClasses_().push_back(C); return C;
}
UClass* UClass::Find(const char* Name) { for (UClass* C : AllClasses_()) if (C->CppName == Name) return C; return nullptr; }
FProperty* UClass::FindPropertyByName(FName N) const { for (FProperty* P : Props) if (P->GetFName() == N) return P; return nullptr; }
UObject* UClass::GetDefaultObject()
{
	if (Default || !Make) return Default;
	GNew_ = { this, nullptr, FName(*(TEXT("Default__") + GetName())), RF_ClassDefaultObject }; Default = Make();
	for (UClass* C : Line)
	{
		const FString& Ini = C->ConfigIni.IsEmpty() ? GGameIni : C->ConfigIni;
		const FString Section = TEXT("/Script/WipeoutBuggy.") + C->GetName();
		for (FProperty* P : Props) { FString V; if (GConfig->GetString(*Section, *P->GetName(), V, Ini)) P->ImportText_InContainer(*V, Default, Default, PPF_None); }
	}
	Default->PostInitProperties(); return Default;
}
void FProperty::CopyCompleteValue_InContainer(void* To, const void* From) const
{
	if (Kind_ == 'f') In_<float>(To) = In_<float>(From);
	else if (Kind_ == 'i') In_<int32>(To) = In_<int32>(From);
	else if (Kind_ == 'b') In_<bool>(To) = In_<bool>(From);
	else if (Kind_ == 'u') for (const FProperty* F : Fields_) F->CopyCompleteValue_InContainer(static_cast<char*>(To) + At_, static_cast<const char*>(From) + At_);
}
void FProperty::ExportTextItem_InContainer(FString& Out, const void* P, const void*, UObject*, int32, UObject*) const
{
	if (Kind_ == 'f') Out += FString::Printf(TEXT("%f"), In_<float>(P));
	else if (Kind_ == 'i') Out += FString::Printf(TEXT("%d"), In_<int32>(P));
	else if (Kind_ == 'b') Out += In_<bool>(P) ? TEXT("True") : TEXT("False");
	else if (Kind_ == 'u')
	{
		Out += TEXT("(");
		const char* Base = static_cast<const char*>(P) + At_;
		for (size_t i = 0; i < Fields_.size(); ++i)
		{
			if (i) Out += TEXT(",");
			Out += Fields_[i]->GetName() + TEXT("=");
			Fields_[i]->ExportTextItem_InContainer(Out, Base, nullptr, nullptr, PPF_None);
		}
		Out += TEXT(")");
	}
}
const TCHAR* FProperty::ImportText_InContainer(const TCHAR* S, void* P, UObject* Owner, int32 Flags) const
{
	const FString Trimmed = FString(S).TrimStartAndEnd();
	if (Kind_ == 'f') In_<float>(P) = FCString::Atof(*Trimmed);
	else if (Kind_ == 'i') In_<int32>(P) = FCString::Atoi(*Trimmed);
	else if (Kind_ == 'b') In_<bool>(P) = Trimmed.ToBool();
	else if (Kind_ == 'u')
	{
		FString Inner = Trimmed;
		if (Inner.StartsWith(TEXT("(")) && Inner.EndsWith(TEXT(")"))) Inner = Inner.Mid(1, Inner.Len() - 2);
		TArray<FString> Parts;
		Inner.ParseIntoArray(Parts, TEXT(","), true);
		char* Base = static_cast<char*>(P) + At_;
		for (const FString& Part : Parts)
		{
			FString K, V;
			if (!Part.Split(TEXT("="), &K, &V)) continue;
			K = K.TrimStartAndEnd(); V = V.TrimStartAndEnd();
			for (const FProperty* F : Fields_) if (F->GetName() == K) { F->ImportText_InContainer(*V, Base, Owner, Flags); break; }
		}
	}
	return S + FCString::Strlen(S);
}
FName MakeUniqueObjectName(UObject*, const UClass* C, FName Base) { static std::unordered_map<std::string, int> N; const FString B = Base.IsNone() ? C->GetName() : Base.ToString(); return FName(*FString::Printf(TEXT("%s_%d"), *B, N[ToUtf8(*B)]++)); }
static AActor* OwnerOf(UObject* O) { while (O) { if (AActor* A = Cast<AActor>(O)) return A; O = O->GetOuter(); } return nullptr; }
UObject* NewObject_(UClass* C, UObject* Outer, FName Name, EObjectFlags F)
{
	if (!C->Make) HarnessFail(("this class can't be made: " + C->CppName).c_str(), __FILE__, __LINE__);
	UObject* Like = C->Props.empty() ? nullptr : C->GetDefaultObject();
	GNew_ = { C, Outer, Name.IsNone() ? MakeUniqueObjectName(Outer, C) : Name, F }; UObject* O = C->Make(); if (Like) for (const FProperty* P : C->Props) P->CopyCompleteValue_InContainer(O, Like);
	if (UActorComponent* X = Cast<UActorComponent>(O)) { X->Owner_ = OwnerOf(Outer); if (X->Owner_) X->Owner_->Comps_.Add(X); }
	if (!O->bDefault_) { GAllObjects_.push_back(O); O->PostInitProperties(); } return O;
}
UPackage* GetTransientPackage() { static UPackage* P = NewObject<UPackage>(); return P; }

// ---- keys
#define KEY2_(k) const FKey EKeys::k(FName(#k));
KEYS_(KEY2_) const FKey EKeys::Invalid;
void EKeys::GetAllKeys(TArray<FKey>& L) {
#define KEY3_(k) L.Add(EKeys::k);
	KEYS_(KEY3_) }
bool FKey::IsAxis1D() const { const FString S = N.ToString(); return (S.Len() > 1 && (S.EndsWith(TEXT("X")) || S.EndsWith(TEXT("Y")))) || S.EndsWith(TEXT("Axis")); }
const FCollisionQueryParams FCollisionQueryParams::DefaultQueryParam; const FCollisionResponseParams FCollisionResponseParams::DefaultResponseParam;
FAttachmentTransformRules FAttachmentTransformRules::KeepRelativeTransform{ 0 }, FAttachmentTransformRules::KeepWorldTransform{ 1 }, FAttachmentTransformRules::SnapToTargetNotIncludingScale{ 2 }, FAttachmentTransformRules::SnapToTargetIncludingScale{ 3 }; FDetachmentTransformRules FDetachmentTransformRules::KeepRelativeTransform{ 0 }, FDetachmentTransformRules::KeepWorldTransform{ 1 };
TMulticastDelegate<void(UWorld*, bool, bool)> FWorldDelegates::OnWorldCleanup; TMulticastDelegate<void(UWorld*)> FWorldDelegates::OnPostWorldCreation, FWorldDelegates::OnWorldBeginTearDown; TMulticastDelegate<void(UWorld*, ELevelTick, float)> FWorldDelegates::OnWorldTickStart, FWorldDelegates::OnWorldPreActorTick, FWorldDelegates::OnWorldPostActorTick; TMulticastDelegate<void(UWorld*)> FCoreUObjectDelegates::PostLoadMapWithWorld; TMulticastDelegate<void(const FString&)> FCoreUObjectDelegates::PreLoadMap; FSimpleMulticastDelegate FCoreDelegates::OnEndFrame, FCoreDelegates::OnBeginFrame, FCoreDelegates::OnFEngineLoopInitComplete, FCoreDelegates::OnPreExit; TMulticastDelegate<void()> FCoreDelegates::ApplicationWillTerminateDelegate;
const EVisibility EVisibility::Visible, EVisibility::Hidden, EVisibility::Collapsed, EVisibility::HitTestInvisible, EVisibility::SelfHitTestInvisible; const FFontOutlineSettings FFontOutlineSettings::NoOutline;

// ---- components
AActor* UActorComponent::GetOwner() const { return Owner_; }
UWorld* UActorComponent::GetWorld() const { return Owner_ ? Owner_->GetWorld() : Super::GetWorld(); }
static void StartTick(FTickFunction& F, UWorld* W, AActor* A, UActorComponent* C) { if (!F.bCanEverTick || F.bHere_ || !W) return; F.bOn_ = F.bOn_ || F.bStartWithTickEnabled; F.bHere_ = true; F.Actor_ = A; F.Comp_ = C; W->Ticks_.push_back(&F); }
static void StopTick(FTickFunction& F, UWorld* W) { F.bOn_ = false; if (F.bHere_) { F.bHere_ = false; W->bSweep_ = true; } }
void UActorComponent::RegisterComponent()
{
	if (bRegistered_ || bDefault_) return; UWorld* W = GetWorld(); if (!W) return; bRegistered_ = true; if (auto* S = Cast<USceneComponent>(this)) S->UpdateBounds(); if (auto* P = Cast<UPrimitiveComponent>(this)) P->Join_(); OnRegister(); if (bAutoActivate) Activate();
	if (Owner_ && Owner_->bBegun_) { StartTick(PrimaryComponentTick, W, Owner_, this); if (!bBegun_) { bBegun_ = true; BeginPlay(); } }
}
void UActorComponent::UnregisterComponent() { if (!bRegistered_) return; bRegistered_ = false; OnUnregister(); if (auto* P = Cast<UPrimitiveComponent>(this)) P->Leave_(); StopTick(PrimaryComponentTick, GetWorld()); }
void UActorComponent::DestroyComponent(bool) { if (bGarbage_) return; if (bBegun_) EndPlay(EEndPlayReason::Destroyed); UnregisterComponent(); if (auto* S = Cast<USceneComponent>(this)) { S->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform); const auto Kids = S->Kids_; for (const auto& K : Kids) K->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform); } if (Owner_) { Owner_->Comps_.Remove(this); if (Owner_->RootComponent.Get() == this) Owner_->RootComponent = nullptr; } bGarbage_ = true; }
void UActorComponent::AddTickPrerequisiteActor(AActor* A) { if (A) PrimaryComponentTick.After_.push_back(&A->PrimaryActorTick); }
void USceneComponent::Work_() const
{
	if (!Parent_) World_ = Rel_; else { const FTransform& P = Parent_->GetComponentTransform(); World_ = Rel_ * P; if (bAbsL_) World_.T = Rel_.T; if (bAbsR_) World_.R = Rel_.R; if (bAbsS_) World_.S = Rel_.S; } bDirty_ = false; const_cast<USceneComponent*>(this)->Bounds = CalcBounds(World_);
}
void USceneComponent::SetWorld_(const FTransform& W, ETeleportType T)
{
	if (!Parent_) { Set_(W, T); return; } FTransform R = W.GetRelativeTransform(Parent_->GetComponentTransform()); if (bAbsL_) R.T = W.T; if (bAbsR_) R.R = W.R; if (bAbsS_) R.S = W.S; Set_(R, T);
}
void USceneComponent::SetupAttachment(USceneComponent* P, FName) { if (Parent_ == P || P == this) return; if (Parent_) Parent_->Kids_.Remove(this); Parent_ = P; if (P) P->Kids_.Add(this); bDirty_ = false; Dirty_(); }
bool USceneComponent::AttachToComponent(USceneComponent* P, const FAttachmentTransformRules& R, FName)
{
	if (!P || P == this) return false; const FTransform W = GetComponentTransform(); const FVector S = Rel_.S; SetupAttachment(P);
	if (R.Kind_ == 1) SetWorld_(W, ETeleportType::None); else if (R.Kind_ == 2) { SetRelativeLocationAndRotation(FVector(), FQuat()); SetWorldScale3D(W.S); } else if (R.Kind_ == 3) Set_(FTransform(FQuat(), FVector(), S), ETeleportType::None); return true;
}
void USceneComponent::DetachFromComponent(const FDetachmentTransformRules& R) { if (!Parent_) return; const FTransform W = GetComponentTransform(); Parent_->Kids_.Remove(this); Parent_ = nullptr; bDirty_ = false; Dirty_(); if (R.Kind_ == 1) Set_(W, ETeleportType::None); }
void USceneComponent::GetChildrenComponents(bool bAll, TArray<USceneComponent*>& Out) const { for (const auto& K : Kids_) { Out.Add(K); if (bAll) K->GetChildrenComponents(true, Out); } }
FVector USceneComponent::GetComponentVelocity() const { for (const USceneComponent* C = this; C; C = C->Parent_) if (const FRigid* R = C->Rigid_()) return R->Seen.V; return FVector(); }

UPrimitiveComponent::UPrimitiveComponent() { CastShadow = bCastDynamicShadow = bReceivesDecals = bCastFarShadow = bAffectDistanceFieldLighting = bAffectDynamicIndirectLighting = bVisibleInRayTracing = bUseAsOccluder = bCastContactShadow = bVisibleInReflectionCaptures = bVisibleInRealTimeSkyCaptures = bRenderInMainPass = bRenderInDepthPass = bAllowCullDistanceVolume = 1; bRenderCustomDepth = bCastInsetShadow = bNeverDistanceCull = bReturnMaterialOnMove = bCastHiddenShadow = 0; }
ECollisionEnabled::Type UPrimitiveComponent::GetCollisionEnabled() const { return Owner_ && !Owner_->bSolid_ ? ECollisionEnabled::NoCollision : On_; }
void UPrimitiveComponent::SetCollisionProfileName(FName N, bool)
{
	On_ = ECollisionEnabled::QueryAndPhysics; Resp_ = FCollisionResponseContainer(ECR_Block);
	if (N == FName("BlockAll")) Type_ = ECC_WorldStatic; else if (N == FName("BlockAllDynamic")) Type_ = ECC_WorldDynamic; else if (N == FName("Vehicle")) Type_ = ECC_Vehicle; else if (N == FName("NoCollision")) { On_ = ECollisionEnabled::NoCollision; Type_ = ECC_WorldStatic; Resp_ = FCollisionResponseContainer(ECR_Ignore); }
	else if (N == FName("OverlapAll") || N == FName("OverlapAllDynamic")) { On_ = ECollisionEnabled::QueryOnly; Type_ = N == FName("OverlapAll") ? ECC_WorldStatic : ECC_WorldDynamic; Resp_ = FCollisionResponseContainer(ECR_Overlap); } else HarnessFail(("unknown collision profile: " + ToUtf8(*N.ToString())).c_str(), __FILE__, __LINE__);
}
bool IsOnlyForTheEyes_(const TCHAR* Task) { return std::u16string_view(Task) == u"Ripples"; }
const FSolid* UPrimitiveComponent::Solid() const { if (bSolidStale_) { bSolidStale_ = false; auto* S = new FSolid(); MakeSolid_(*S); S->Finish(); delete Solid_; Solid_ = S; if (S->Empty()) { delete S; Solid_ = nullptr; } } return Solid_; }
static bool bByPhysics = false;
void USceneComponent::CountPhysMoves_() const
{
	if (bByPhysics || !FHarnessCounters::bActive.load(std::memory_order_relaxed)) return;
	auto Check = [](const USceneComponent* C, auto& Self, bool bRoot) -> void
	{
		if (!bRoot && C->bAbsL_ && C->bAbsR_ && C->bAbsS_) return;
		if (const auto* P = Cast<UPrimitiveComponent>(C))
		{
			if (!P->Rigid && !P->bDisableCollision && P->GetCollisionEnabled() != ECollisionEnabled::NoCollision)
				FHarnessCounters::PhysMoves.fetch_add(1, std::memory_order_relaxed);
		}
		for (const auto& K : C->Kids_) if (K) Self(K.Get(), Self, false);
	};
	Check(this, Check, true);
}
void UPrimitiveComponent::Moved_(ETeleportType)
{
	if (Rigid && !bByPhysics) { const FTransform& X = GetComponentTransform(); Rigid->GivePlace(X.T, X.R); }
	if (Ground_ >= 0) if (UWorld* W = GetWorld(); W && W->bBegun_) if (!W->GroundLoose_[Ground_]) { W->GroundLoose_[Ground_] = 1; if (auto* M = Cast<UStaticMeshComponent>(this); M && GroundShape_) M->Mesh_->Solid_ = GroundShape_(); W->Solids_.push_back(this); Stale_(); }
	if (Solid_ && !(Rel_.S == FVector(1, 1, 1))) Stale_();
}
void UPrimitiveComponent::Join_() { if (bInWorld_) return; bInWorld_ = true; if (Ground_ < 0) { GetWorld()->Solids_.push_back(this); ++Shapes_; } if (Rigid) Weigh_(); }
void UPrimitiveComponent::Leave_() { if (!bInWorld_) return; bInWorld_ = false; std::erase(GetWorld()->Solids_, this); ++Shapes_; }
void UPrimitiveComponent::SetSimulatePhysics(bool b) { if (!b) { Rigid.reset(); return; } if (Rigid) return; Rigid = std::make_shared<FRigid>(); const FTransform& X = GetComponentTransform(); Rigid->GivePlace(X.T, X.R); Weigh_(); }
/**
 * The weight of a body with everything solid that hangs on it, as Unreal 5.9 works it out (BodyInstance.cpp, UpdateMassProperties, and BodyUtils.cpp).
 * Every component counts with its own settings first: the car's roof has a weight of its own on top of the one that was set for the hull, and moving the middle or scaling the inertia only touches the component that asks for it.
 * The inertia scale is a scale of the size, as if the body were that much longer, wider and higher with the same weight. So 1.6 along the car makes it far harder to swing round.
 */
void UPrimitiveComponent::Weigh_()
{
	if (!Rigid) return; BodyInstance.bStale_ = false; Rigid->Balls.clear();
	struct FTensor
	{
		double M[3][3] = {};
		void Add(const FTensor& O, double By = 1) { for (int i = 0; i < 3; ++i) for (int j = 0; j < 3; ++j) M[i][j] += O.M[i][j] * By; }
		/** The same body's inertia around a point that is this far from its middle. */
		void Shift(const FVector& D, double Mass) { const double X[3] = { D.X, D.Y, D.Z }, All = D | D; for (int i = 0; i < 3; ++i) for (int j = 0; j < 3; ++j) M[i][j] += Mass * ((i == j ? All : 0) - X[i] * X[j]); }
		static FTensor Turned(const FVector& I, const FQuat& Q) { const FVector A[3] = { Q.RotateVector(FVector(1, 0, 0)), Q.RotateVector(FVector(0, 1, 0)), Q.RotateVector(FVector(0, 0, 1)) }; const double D[3] = { I.X, I.Y, I.Z }; FTensor T; for (int k = 0; k < 3; ++k) { const double X[3] = { A[k].X, A[k].Y, A[k].Z }; for (int i = 0; i < 3; ++i) for (int j = 0; j < 3; ++j) T.M[i][j] += D[k] * X[i] * X[j]; } return T; }
	};
	struct FWeight { double Mass = 0; FVector Mid; FTensor I; };
	const auto Together = [](const std::vector<FWeight>& L) { FWeight All; for (const FWeight& W : L) { All.Mass += W.Mass; All.Mid += W.Mid * W.Mass; } if (All.Mass > 0) All.Mid = All.Mid / All.Mass; for (const FWeight& W : L) { All.I.Add(W.I); All.I.Shift(W.Mid - All.Mid, W.Mass); } return All; };
	std::vector<FWeight> Bodies;
	const FTransform Me(GetComponentQuat(), GetComponentLocation()); std::vector<const USceneComponent*> All{ this }; for (size_t i = 0; i < All.size(); ++i) for (const auto& K : All[i]->Kids_) All.push_back(K);
	for (const USceneComponent* S : All)
	{
		const auto* P = Cast<const UPrimitiveComponent>(S); if (!P || (P != this && (P->Rigid || (P->On_ != ECollisionEnabled::QueryAndPhysics && P->On_ != ECollisionEnabled::PhysicsOnly)))) continue; const FSolid* X = P->Solid(); if (!X) continue; const FTransform To = FTransform(P->GetComponentQuat(), P->GetComponentLocation()).GetRelativeTransform(Me);
		const double Density = 0.001 * (P->Phys_ ? P->Phys_->Density : 1.f); std::vector<FWeight> Parts;
		for (const auto& B : X->Boxes)
		{
			const FVector H = B.Half; FWeight W; W.Mass = 8 * H.X * H.Y * H.Z * Density; W.Mid = To.TransformPosition(B.Center); W.I = FTensor::Turned(FVector(H.Y * H.Y + H.Z * H.Z, H.X * H.X + H.Z * H.Z, H.X * H.X + H.Y * H.Y) * (W.Mass / 3), To.R * B.R); Parts.push_back(W);
			const double r = std::min({ H.X, H.Y, H.Z }) * 0.999; const FVector E(H.X - r, H.Y - r, H.Z - r); const int nx = std::max(1, int(std::ceil(2 * E.X / (r * 1.1)))), ny = std::max(1, int(std::ceil(2 * E.Y / (r * 1.1)))), nz = std::max(1, int(std::ceil(2 * E.Z / (r * 1.1))));
			for (int i = 0; i <= nx; ++i) for (int j = 0; j <= ny; ++j) for (int k = 0; k <= nz; ++k) if ((k == 0 || k == nz || E.Z < 1)) { if (E.Z < 1 && k) continue; Rigid->Balls.push_back({ To.TransformPosition(B.Center + B.R.RotateVector(FVector(-E.X + 2 * E.X * i / nx, -E.Y + 2 * E.Y * j / ny, E.Z < 1 ? 0 : -E.Z + 2 * E.Z * k / nz))), r }); }
		}
		for (const auto& K : X->Capsules)
		{
			const FVector A = To.TransformPosition(K.A), B = To.TransformPosition(K.B); const double L = (B - A).Size(), r = K.R, Tube = UE_DOUBLE_PI * r * r * L * Density, Ends = UE_DOUBLE_PI * r * r * r * 4 / 3 * Density; const FVector D = L > 1e-6 ? (B - A) / L : FVector(0, 0, 1);
			const double Along = Tube * r * r / 2 + Ends * r * r * 2 / 5, Across = Tube * (3 * r * r + L * L) / 12 + Ends * (r * r * 2 / 5 + L * L / 4 + L * r * 3 / 8);
			FWeight W; W.Mass = Tube + Ends; W.Mid = (A + B) / 2; const double X3[3] = { D.X, D.Y, D.Z }; for (int i = 0; i < 3; ++i) for (int j = 0; j < 3; ++j) W.I.M[i][j] = (i == j ? Across : 0) + (Along - Across) * X3[i] * X3[j]; Parts.push_back(W);
			const int n = std::max(1, int(std::ceil(L / r))); for (int i = 0; i <= n; ++i) Rigid->Balls.push_back({ A + (B - A) * (double(i) / n), r });
		}
		if (Parts.empty()) continue;
		// What was set for this component. Without a weight of its own, Unreal takes the one from its size to the power of 0.75.
		FWeight W = Together(Parts); const FBodyInstance& Is = P->BodyInstance; const double Mass = Is.Mass_ > 0 ? Is.Mass_ : std::max(std::pow(W.Mass, 0.75), 0.001), By = Mass / W.Mass; FTensor I; I.Add(W.I, By); W.I = I; W.Mass = Mass;
		if (const FVector S3 = Is.InertiaTensorScale; !(S3 - FVector(1, 1, 1)).IsNearlyZero(1e-3))
		{
			const double Sc[3] = { S3.X, S3.Y, S3.Z }, Half = (W.I.M[0][0] + W.I.M[1][1] + W.I.M[2][2]) / 2; double Q[3]; for (int i = 0; i < 3; ++i) Q[i] = (Half - W.I.M[i][i]) * Sc[i] * Sc[i];
			for (int i = 0; i < 3; ++i) for (int j = 0; j < 3; ++j) W.I.M[i][j] = i == j ? Q[0] + Q[1] + Q[2] - Q[i] : W.I.M[i][j] * Sc[i] * Sc[j];
		}
		// Unreal adds this along each axis by itself, and not around it. That's how it is.
		const FVector N = To.R.RotateVector(Is.Nudge_); W.Mid += N; W.I.M[0][0] += Mass * N.X * N.X; W.I.M[1][1] += Mass * N.Y * N.Y; W.I.M[2][2] += Mass * N.Z * N.Z; Bodies.push_back(W);
	}
	if (Bodies.empty()) return; const FWeight W = Together(Bodies); Rigid->M = W.Mass; Rigid->Com = W.Mid; Rigid->SetInertia(W.I.M);
	Rigid->Reach = 0; for (const auto& B : Rigid->Balls) Rigid->Reach = std::max(Rigid->Reach, (B.At - Rigid->Com).Size() + B.R);
}
UMaterialInstanceDynamic* UPrimitiveComponent::CreateDynamicMaterialInstance(int32 i, UMaterialInterface* M, FName) { auto* D = NewObject<UMaterialInstanceDynamic>(this); D->Parent = M ? M : GetMaterial(i); SetMaterial(i, D); return D; }
void UBoxComponent::MakeSolid_(FSolid& S) const { S.AddBox(FVector(), GetScaledBoxExtent()); }
void UCapsuleComponent::MakeSolid_(FSolid& S) const { const double L = HalfHeight_ - Radius_; S.AddCapsule(FVector(0, 0, -L), FVector(0, 0, L), Radius_); }
void UStaticMeshComponent::MakeSolid_(FSolid& S) const
{
	if (!Mesh_) return; const FVector K = GetComponentScale(); const bool bAsIs = K.Equals(FVector(1, 1, 1), 1e-4);
	if (Mesh_->Solid_) { if (bAsIs) { S = *Mesh_->Solid_; return; } const FSolid& M = *Mesh_->Solid_; for (const auto& C : M.Capsules) S.AddCapsule(C.A * K, C.B * K, C.R * K.X); if (M.Mesh) { S.Mesh = std::make_shared<FTriMesh>(); S.Mesh->Surface = M.Mesh->Surface; const auto Big = [&](const FVector3f& V) { return FVector3f(float(V.X * K.X), float(V.Y * K.Y), float(V.Z * K.Z)); }; for (const FTri& T : M.Mesh->Tris) S.Mesh->Tris.push_back({ Big(T.A), Big(T.B), Big(T.C) }); } for (const auto& B : M.Boxes) S.Boxes.push_back({ B.Center * K, B.Half * K.GetAbs(), B.R }); return; }
	if (Mesh_->Setup_) { for (const FKConvexElem& E : Mesh_->Setup_->AggGeom.ConvexElems) { TArray<FVector> P; for (const FVector& V : E.VertexData) P.Add(V * K); S.AddHull(P); } for (const FKBoxElem& B : Mesh_->Setup_->AggGeom.BoxElems) S.AddBox(B.Center * K, FVector(B.X, B.Y, B.Z) * K * 0.5); }
}
FBoxSphereBounds UStaticMeshComponent::CalcBounds(const FTransform& X) const { return Mesh_ ? Mesh_->GetBounds().TransformBy(X) : FBoxSphereBounds(X.T, FVector(), 0); }
void UStaticMeshComponent::GetLocalBounds(FVector& A, FVector& B) const { if (Mesh_) { A = Mesh_->Box_.Min; B = Mesh_->Box_.Max; } else A = B = FVector(); }
UMaterialInterface* UStaticMeshComponent::GetMaterial(int32 i) const { return Mats_.IsValidIndex(i) && Mats_[i] ? Mats_[i].Get() : Mesh_ ? Mesh_->GetMaterial(i) : nullptr; }
int32 UStaticMeshComponent::GetNumMaterials() const { return Mesh_ ? FMath::Max(1, Mesh_->Slots_.Num()) : 0; }
UBodySetup* UStaticMeshComponent::GetBodySetup() { return Mesh_ ? Mesh_->Setup_.Get() : nullptr; }

// ---- actors
AActor::AActor() { if (Outer_) World_ = Cast<UWorld>(Outer_); }
ATargetPoint::ATargetPoint() { RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); } AStaticMeshActor::AStaticMeshActor() { C_ = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("StaticMeshComponent0")); C_->SetCollisionProfileName(TEXT("BlockAll")); RootComponent = C_; } ACameraActor::ACameraActor() { C_ = CreateDefaultSubobject<UCameraComponent>(TEXT("CameraComponent")); RootComponent = C_; }
UGameInstance* AActor::GetGameInstance() const { return World_ ? World_->Game_ : nullptr; }
FTimerManager& AActor::GetWorldTimerManager() const { return World_->Timers_; }
float AActor::GetActorTimeDilation() const { return CustomTimeDilation * World_->Settings_->TimeDilation; } float AActor::GetGameTimeSinceCreation() const { return float(World_->TimeSeconds - Born_); }
void AActor::SetLifeSpan(float S) { DieAt_ = S > 0 ? World_->TimeSeconds + S : 0; }
void AActor::GetAttachedActors(TArray<AActor*>& Out, bool bReset, bool) const { if (bReset) Out.Reset(); if (!RootComponent) return; TArray<USceneComponent*> L; RootComponent->GetChildrenComponents(true, L); for (USceneComponent* C : L) if (AActor* A = C->GetOwner()) if (A != this) Out.AddUnique(A); }
FBox AActor::GetComponentsBoundingBox(bool bAll, bool) const { FBox B(ForceInit); for (UActorComponent* C : Comps_) if (auto* P = Cast<UPrimitiveComponent>(C)) if (P->bRegistered_ && (bAll || P->GetCollisionEnabled() != ECollisionEnabled::NoCollision)) B += P->CalcBounds(P->GetComponentTransform()).GetBox(); return B; }
void AActor::GetActorBounds(bool bSolidOnly, FVector& O, FVector& E, bool) const { const FBox B = GetComponentsBoundingBox(!bSolidOnly); O = B.IsValid ? B.GetCenter() : GetActorLocation(); E = B.IsValid ? B.GetExtent() : FVector(); }
void AActor::RegisterAllComponents() { const TArray<UActorComponent*> L = Comps_.Array(); for (UActorComponent* C : L) C->RegisterComponent(); }
static void BeginActor(AActor* A)
{
	if (A->bBegun_ || A->bGoing_) return; StartTick(A->PrimaryActorTick, A->World_, A, nullptr); const TArray<UActorComponent*> L = A->Comps_.Array(); for (UActorComponent* C : L) if (C->bRegistered_ && !C->bGarbage_) { StartTick(C->PrimaryComponentTick, A->World_, A, C); if (!C->bBegun_) { C->bBegun_ = true; C->BeginPlay(); } }
	if (A->InitialLifeSpan > 0) A->SetLifeSpan(A->InitialLifeSpan); A->BeginPlay(); A->bBegun_ = true;
}
AActor* AActor::FinishSpawning(const FTransform& X, bool, const void*)
{
	if (bSpawned_) return this; bSpawned_ = true; if (RootComponent && !RootComponent->Parent_) { FTransform T = X; RootComponent->Set_(T, ETeleportType::TeleportPhysics); } RegisterAllComponents(); OnConstruction(X); PostInitializeComponents(); if (World_->bBegun_) BeginActor(this); return this;
}
bool AActor::Destroy(bool, bool)
{
	if (bGoing_ || !World_) return bGoing_; bGoing_ = true; if (bBegun_) EndPlay(EEndPlayReason::Destroyed); Destroyed(); TArray<AActor*> Hang; GetAttachedActors(Hang); for (AActor* A : Hang) if (A->RootComponent) A->RootComponent->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform);
	const TArray<UActorComponent*> L = Comps_.Array(); for (UActorComponent* C : L) { if (C->bBegun_) C->EndPlay(EEndPlayReason::Destroyed); C->UnregisterComponent(); C->bGarbage_ = true; } if (RootComponent) RootComponent->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform); StopTick(PrimaryActorTick, World_); World_->bSweep_ = true; bGarbage_ = true; return true;
}
void APawn::PawnClientRestart() { if (!InputComponent) { InputComponent = NewObject<UEnhancedInputComponent>(this); SetupPlayerInputComponent(InputComponent); InputComponent->RegisterComponent(); } }
APlayerController* APawn::GetLocalViewingPlayerController() const { return Cast<APlayerController>(Controller.Get()); }
void AController::Possess(APawn* P) { if (Pawn_ && Pawn_ != P) UnPossess(); if (!P) return; if (P->Controller && P->Controller != this) P->Controller->UnPossess(); Pawn_ = P; P->PossessedBy(this); P->PrimaryActorTick.After_.push_back(&PrimaryActorTick); SetControlRotation(P->GetActorRotation()); OnPossess(P); }
void AController::UnPossess() { if (!Pawn_) return; APawn* P = Pawn_; Pawn_ = nullptr; std::erase(P->PrimaryActorTick.After_, &PrimaryActorTick); P->UnPossessed(); }
void AController::GetPlayerViewPoint(FVector& L, FRotator& R) const { if (const auto* P = Cast<const APlayerController>(this)) if (P->PlayerCameraManager) { P->PlayerCameraManager->GetCameraViewPoint(L, R); return; } if (AActor* A = GetViewTarget()) { L = A->GetActorLocation(); R = A->GetActorRotation(); } }
APlayerController::APlayerController() { PrimaryActorTick.bCanEverTick = true; PrimaryActorTick.bTickEvenWhenPaused = true; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("TransformComponent0")); }
void APlayerController::OnPossess(APawn* P) { SetViewTarget(P); P->PawnClientRestart(); }
void APlayerController::TickActor_(float Dt, bool bPaused) { if (!bPaused || bShouldPerformFullTickWhenPaused) { PlayerTick(Dt); Tick(Dt); } Fresh_.Reset(); Gone_.Reset(); }
bool APlayerController::InputKey(const FInputKeyEventArgs& A) { if (A.Event == IE_Released) { if (Down_.Remove(A.Key)) Gone_.Add(A.Key); } else { if (!Down_.Contains(A.Key)) Fresh_.Add(A.Key); Down_.Add(A.Key, A.AmountDepressed); } return true; }
bool APlayerController::SetPause(bool b, TDelegate<bool()> D) { UWorld* W = GetWorld(); if (b) { if (W->Mode_) return W->Mode_->SetPause(this, D); W->bPaused_ = true; } else W->bPaused_ = false; return true; }
bool APlayerController::IsPaused() const { return GetWorld()->IsPaused(); }
APawn* AHUD::GetOwningPawn() const { APlayerController* C = GetOwningPlayerController(); return C ? C->GetPawn() : nullptr; }
static FTransform CameraAt(const APlayerController* C) { AActor* A = C ? C->GetViewTarget() : nullptr; if (!A) return FTransform(); if (auto* K = A->FindComponentByClass<UCameraComponent>()) return K->GetComponentTransform(); return A->GetActorTransform(); }
FMatrix FSceneViewProjectionData::Lens_(const FVector& Eye, const FRotator& Way, double Fov)
{
	const FMatrix Axes = FRotationMatrix(Way); const FVector F = Axes.GetScaledAxis(EAxis::X), R = Axes.GetScaledAxis(EAxis::Y), U = Axes.GetScaledAxis(EAxis::Z);
	const double T = std::tan(FMath::DegreesToRadians(Fov * .5)); const FVector X = R * (1. / T), Y = U * (1920. / 1080. / T); FMatrix M;
	const double Col[4][4] = { { X.X, X.Y, X.Z, -(X | Eye) }, { Y.X, Y.Y, Y.Z, -(Y | Eye) }, { 0, 0, 0, 10 }, { F.X, F.Y, F.Z, -(F | Eye) } };
	for (int c = 0; c < 4; ++c) for (int r = 0; r < 4; ++r) M.M[r][c] = Col[c][r];
	return M;
}
bool ULocalPlayer::GetProjectionData(FViewport*, FSceneViewProjectionData& Out, int32) const
{
	if (!FSlateTape::On || !PlayerController || !PlayerController->PlayerCameraManager) return false;
	Out.All_ = FSceneViewProjectionData::Lens_(PlayerController->PlayerCameraManager->GetCameraLocation(), PlayerController->PlayerCameraManager->GetCameraRotation(), PlayerController->PlayerCameraManager->GetFOVAngle());
	return true;
}
FVector APlayerCameraManager::GetCameraLocation() const { return CameraAt(Of_).T; } FRotator APlayerCameraManager::GetCameraRotation() const { return CameraAt(Of_).R.Rotator(); }

// ---- time
static uint64 NextTimer = 0;
void FTimerManager::Put_(FTimerHandle& H, const FTimerDelegate& D, float Rate, bool bLoop, float First) { ClearTimer(H); if (Rate <= 0) return; H.Id = ++NextTimer; L.push_back({ H.Id, D, Now + (First >= 0 ? First : Rate), Rate, bLoop, false, GFrameCounter }); }
FTimerHandle FTimerManager::SetTimerForNextTick(const FTimerDelegate& D) { FTimerHandle H; H.Id = ++NextTimer; L.push_back({ H.Id, D, Now, 0, false, true, GFrameCounter }); return H; }
void FTimerManager::ClearTimer(FTimerHandle& H) { if (H.Id) for (FOne& O : L) if (O.Id == H.Id) O.Id = 0; H.Id = 0; }
bool FTimerManager::IsTimerActive(FTimerHandle H) const { if (H.Id) for (const FOne& O : L) if (O.Id == H.Id) return true; return false; }
void FTimerManager::ClearAllTimersForObject(const void*) { HarnessFail("ClearAllTimersForObject isn't built", __FILE__, __LINE__); }
void FTimerManager::Tick(double Dt)
{
	Now += Dt; const uint64 Last = NextTimer; std::vector<std::pair<double, uint64>> Due; for (const FOne& O : L) if (O.Id && O.At <= Now) Due.push_back({ O.At, O.Id }); std::sort(Due.begin(), Due.end());
	for (const auto& Entry : Due)
	{
		const uint64 Id = Entry.second;
		const auto Find = [&]() -> FOne* { for (FOne& O : L) if (O.Id == Id) return &O; return nullptr; }; FOne* O = Find(); if (!O || Id > Last) continue; const FTimerDelegate D = O->D; if (!D.IsBound()) { O->Id = 0; continue; }
		if (!O->bLoop) { O->Id = 0; D.Execute(); continue; } const int Times = 1 + int((Now - O->At) / O->Rate); for (int i = 0; i < Times; ++i) { D.Execute(); O = Find(); if (!O) break; O->At += O->Rate; }
	}
	std::erase_if(L, [](const FOne& O) { return !O.Id; });
}
FTSTicker::FDelegateHandle FTSTicker::AddTicker(const FTickerDelegate& D, float Every) { static uint64 N = 0; FDelegateHandle H; H.Id = ++N; L.push_back({ H.Id, D, Every, Every }); return H; }
void FTSTicker::Tick(float Dt) { for (size_t i = 0, N = L.size(); i < N; ++i) { if (!L[i].Id || (L[i].Wait -= Dt) > 0) continue; const FTickerDelegate D = L[i].D; const bool bAgain = D.IsBound() && D.Execute(Dt); if (bAgain) L[i].Wait = L[i].Every; else L[i].Id = 0; } std::erase_if(L, [](const FOne& O) { return !O.Id; }); }

// ---- the world
AActor* UWorld::Spawn_(UClass* C, const FTransform& X, const FActorSpawnParameters& P)
{
	if (!C || !C->IsChildOf(AActor::StaticClass())) return nullptr; AActor* A = static_cast<AActor*>(NewObject_(C, this, P.Name, P.ObjectFlags)); A->World_ = this; A->Owner_ = P.Owner; A->Instigator_ = P.Instigator; A->Born_ = TimeSeconds;
	Actors_.push_back(A); for (UClass* K : C->Line) ByClass_[K].push_back(A); if (P.CustomPreSpawnInitalization) P.CustomPreSpawnInitalization(A);
	if (P.bDeferConstruction) { if (A->RootComponent) A->RootComponent->Set_(X, ETeleportType::TeleportPhysics); return A; } A->FinishSpawning(X); return A->bGoing_ ? nullptr : A;
}
void UWorld::Begin_()
{
	for (UWorldSubsystem* S : Subs_) S->OnWorldBeginPlay(*this); if (Mode_) Mode_->StartPlay(); bBegun_ = true; for (size_t i = 0; i < Actors_.size(); ++i) BeginActor(Actors_[i]); OnWorldBeginPlay.Broadcast();
}
void AGameModeBase::StartPlay() {} bool AGameModeBase::Pause_(APlayerController* P) { if (P) P->GetWorld()->bPaused_ = true; return P; }
APawn* AGameModeBase::SpawnDefaultPawnAtTransform_Implementation(AController* C, const FTransform& X) { UClass* K = GetDefaultPawnClassForController(C); return K ? GetWorld()->SpawnActor<APawn>(K, X) : nullptr; }
void AGameModeBase::RestartPlayer(AController* C) { AActor* At = ChoosePlayerStart(C); if (!At) At = C; if (!C->GetPawn()) { const FRotator R(0, At->GetActorRotation().Yaw, 0); if (APawn* P = SpawnDefaultPawnAtTransform_Implementation(C, FTransform(R, At->GetActorLocation()))) C->Possess(P); } }
void UWorld::RunTick_(FTickFunction* F, float Dt)
{
	if (F->Done_ == Frame_ || !F->bOn_ || !F->bHere_ || (bPausedFrame_ && !F->bTickEvenWhenPaused)) return; if (F->TickGroup > Now_) return;
	for (size_t i = 0; i < F->After_.size(); ++i) { FTickFunction* B = F->After_[i]; if (B->Done_ == Frame_ || !B->bOn_ || !B->bHere_ || (bPausedFrame_ && !B->bTickEvenWhenPaused)) continue; if (B->TickGroup > Now_) return; RunTick_(B, Dt); }
	if (F->Done_ == Frame_) return; F->Done_ = Frame_; if (!F->bOn_) return; float D = Dt;
	if (F->TickInterval > 0) { F->Wait_ += Dt; if (F->Wait_ < F->TickInterval) return; D = F->Wait_; F->Wait_ = 0; }
	if (F->Comp_) F->Comp_->TickComponent(D * (F->Actor_ ? F->Actor_->CustomTimeDilation : 1.f), bPausedFrame_ ? LEVELTICK_PauseTick : LEVELTICK_All, static_cast<FActorComponentTickFunction*>(F)); else F->Actor_->TickActor_(D * F->Actor_->CustomTimeDilation, bPausedFrame_);
}
void UWorld::RunTicks_(ETickingGroup G, float Dt) { Now_ = G; for (size_t i = 0; i < Ticks_.size(); ++i) RunTick_(Ticks_[i], Dt); }
void UWorld::Step(float Real)
{
	++Frame_; ++GFrameCounter; bPausedFrame_ = bPaused_; FApp::Delta_ = Real; FApp::Now_ += Real; FCoreDelegates::OnBeginFrame.Broadcast(); RealTimeSeconds += Real; const float Dt = FMath::Clamp(Real * Settings_->TimeDilation, Settings_->MinUndilatedFrameTime, Settings_->MaxUndilatedFrameTime);
	if (!bPausedFrame_) { TimeSeconds += Dt; UnpausedSeconds_ += Dt; } DeltaTimeSeconds = Dt; FWorldDelegates::OnWorldTickStart.Broadcast(this, LEVELTICK_All, Dt); FWorldDelegates::OnWorldPreActorTick.Broadcast(this, LEVELTICK_All, Dt);
	RunTicks_(TG_PrePhysics, Dt); RunTicks_(TG_StartPhysics, Dt); if (!bPausedFrame_) Physics_(Dt); RunTicks_(TG_DuringPhysics, Dt); RunTicks_(TG_EndPhysics, Dt); RunTicks_(TG_PostPhysics, Dt);
	if (!bPausedFrame_) { Timers_.Tick(Dt); for (UWorldSubsystem* S : Subs_) if (auto* T = Cast<UTickableWorldSubsystem>(S)) T->Tick(Dt); } RunTicks_(TG_PostUpdateWork, Dt); FWorldDelegates::OnWorldPostActorTick.Broadcast(this, LEVELTICK_All, Dt);
	if (!bPausedFrame_) for (size_t i = 0; i < Actors_.size(); ++i) if (AActor* A = Actors_[i]; A->DieAt_ > 0 && A->DieAt_ <= TimeSeconds && !A->bGoing_) A->Destroy();
	FTSTicker::GetCoreTicker().Tick(Real); FCoreDelegates::OnEndFrame.Broadcast();
	if (bSweep_) { bSweep_ = false; std::erase_if(Ticks_, [](FTickFunction* F) { return !F->bHere_; }); const auto Gone = [](AActor* A) { return A->bGoing_; }; std::erase_if(Actors_, Gone); for (auto& [C, L] : ByClass_) std::erase_if(L, Gone); std::erase_if(GAllObjects_, [](UObject* O) { return O->bGarbage_; }); }
}

// ---- questions
bool UWorld::Counts_(const UPrimitiveComponent* C, int Channel, uint32 Types, const FCollisionQueryParams& Q, int Least) const
{
	if (!C || !C->Queries_() || (C->Owner_ && (!C->Owner_->bSolid_ || C->Owner_->bGoing_))) return false; if (Channel >= 0 ? C->Resp_.R_[Channel] < Least : !(Types & (1u << C->Type_))) return false;
	for (const AActor* A : Q.Actors_) if (A == C->Owner_) return false; for (const UPrimitiveComponent* P : Q.Comps_) if (P == C) return false; return true;
}
static FTransform Bare(const USceneComponent* C) { const FTransform& X = C->GetComponentTransform(); return FTransform(X.R, X.T); }
bool UWorld::Ray_(FHitResult& H, const FVector& A, const FVector& B, double Radius, int Channel, uint32 Types, const FCollisionQueryParams& Q) const
{
	FTouch Best; UPrimitiveComponent* Who = nullptr; bool bGround = false; H = FHitResult(1.f); H.TraceStart = A; H.TraceEnd = B;
	if (Ground_ && Ground_->Mesh.Sweep(A, B, Radius, Best, [&](int32 P) { return !GroundLoose_[P] && Counts_(GroundParts_[P], Channel, Types, Q, ECR_Block); })) { Who = GroundParts_[Best.Piece]; bGround = true; }
	const FVector Lo(std::min(A.X, B.X) - Radius, std::min(A.Y, B.Y) - Radius, std::min(A.Z, B.Z) - Radius), Hi(std::max(A.X, B.X) + Radius, std::max(A.Y, B.Y) + Radius, std::max(A.Z, B.Z) + Radius);
	// Most parts of a world have no shape at all, and a crowd asks for the ground a few hundred times a frame.
	if (ShapesAt_ != UPrimitiveComponent::Shapes_) { Shapes_.clear(); for (UPrimitiveComponent* C : Solids_) if (C->Solid()) Shapes_.push_back(C); ShapesAt_ = UPrimitiveComponent::Shapes_; }
	for (UPrimitiveComponent* C : Shapes_)
	{
		const FSolid* S = C->Solid_; const FVector& P = C->GetComponentTransform().T; const double R = S->Reach;
		if (P.X - R > Hi.X || P.X + R < Lo.X || P.Y - R > Hi.Y || P.Y + R < Lo.Y || P.Z - R > Hi.Z || P.Z + R < Lo.Z || !Counts_(C, Channel, Types, Q, ECR_Block)) continue;
		// The ball around a wide flat piece of land reaches over a dozen of its neighbours. Its box doesn't.
		const FQuat& Turn = C->GetComponentTransform().R; const FBox& L = S->Local; if (!Turn.X && !Turn.Y && !Turn.Z && (P.X + L.Min.X - 1 > Hi.X || P.X + L.Max.X + 1 < Lo.X || P.Y + L.Min.Y - 1 > Hi.Y || P.Y + L.Max.Y + 1 < Lo.Y || P.Z + L.Min.Z - 1 > Hi.Z || P.Z + L.Max.Z + 1 < Lo.Z)) continue;
		if (S->Sweep(Bare(C), A, B, Radius, Best)) { Who = C; bGround = false; }
	}
	H.Location = Who ? Best.Center : B; if (!Who) return false; H.bBlockingHit = 1; H.bStartPenetrating = Best.bInside; H.Time = float(Best.Time); H.Distance = float((B - A).Size() * Best.Time); H.ImpactPoint = Best.Point; H.Normal = H.ImpactNormal = Best.Normal; H.PenetrationDepth = float(Best.Depth); H.Comp_ = Who; H.FaceIndex = Best.Face; H.BoneName = NAME_None;
	if (Q.bReturnPhysicalMaterial) H.PhysMaterial = Who->Phys_ ? Who->Phys_.Get() : bGround || Best.Surface ? UPhysicalMaterial::Of_(Best.Surface) : UPhysicalMaterial::Of_(-1); return true;
}
bool UWorld::Touch_(TArray<FOverlapResult>* Out, const FVector& P, const FQuat& R, int Channel, uint32 Types, const FCollisionShape& S, const FCollisionQueryParams& Q, bool bBlockOnly) const
{
	if (Out) Out->Reset(); const bool bBall = !S.Kind_; const int Least = bBlockOnly ? ECR_Block : ECR_Overlap; bool bAny = false; const auto Add = [&](UPrimitiveComponent* C) { bAny = true; if (Out) { FOverlapResult O; O.Comp_ = C; O.bBlockingHit = Channel < 0 || C->Resp_.R_[Channel] == ECR_Block; Out->Add(O); } };
	const FVector X = R.GetAxisX().GetAbs() * S.Half_.X + R.GetAxisY().GetAbs() * S.Half_.Y + R.GetAxisZ().GetAbs() * S.Half_.Z, E = bBall ? FVector(S.Half_.X) : X; std::vector<int32> Seen;
	if (Ground_) Ground_->Mesh.Near(P - E, P + E, [&](int32 i) { const int32 K = Ground_->Mesh.Piece[i]; if (GroundLoose_[K] || std::find(Seen.begin(), Seen.end(), K) != Seen.end() || !Counts_(GroundParts_[K], Channel, Types, Q, Least)) return true; const FTri& T = Ground_->Mesh.Tris[i]; if (bBall ? FVector::DistSquared(NearestOnTri(T, P), P) >= S.Half_.X * S.Half_.X : !BoxMeetsTri(P, R, S.Half_, T)) return true; Seen.push_back(K); Add(GroundParts_[K]); return Out != nullptr; });
	if (bAny && !Out) return true; for (UPrimitiveComponent* C : Solids_) if (const FSolid* K = C->Solid()) if (Counts_(C, Channel, Types, Q, Least) && K->Meets(Bare(C), P, R, S.Half_, bBall)) { Add(C); if (!Out) return true; } return bAny;
}

// ---- the car against the world
/** The body that moves with this shape: its own, or the one of what it hangs on. A car's roof is part of the car. */
static UPrimitiveComponent* Mover(UPrimitiveComponent* C) { for (USceneComponent* S = C; S; S = S->Parent_) if (auto* P = Cast<UPrimitiveComponent>(S); P && P->Rigid) return P; return nullptr; }
/** Where a shape really is for the physics. What the game sees of a moving body is a little older. */
static FTransform Really(UPrimitiveComponent* C, const UPrimitiveComponent* By) { const FTransform X = Bare(C); if (!By) return X; const FTransform P = Bare(By); const FRigid& B = *By->Rigid; return FTransform(B.R * (P.R.Inverse() * X.R), B.X + B.R.RotateVector(P.R.UnrotateVector(X.T - P.T))); }
static void Contacts(UWorld* W, UPrimitiveComponent* C, FRigid& B, double Dt, std::vector<FContact>& Out)
{
	const double Margin = (B.V.Size() + B.W.Size() * B.Reach) * Dt + 2; const FVector Mid = B.Center(), E(B.Reach + Margin); static const FCollisionQueryParams None; std::vector<FVector> At(B.Balls.size()); for (size_t i = 0; i < At.size(); ++i) At[i] = B.X + B.R.RotateVector(B.Balls[i].At);
	const auto Blocks = [&](UPrimitiveComponent* O) { if (O == C || !O->Bumps_() || O->Owner_ == C->Owner_ || !O->Owner_->bSolid_ || O->Resp_.R_[C->Type_] != ECR_Block || C->Resp_.R_[O->Type_] != ECR_Block) return false; for (AActor* A : C->Skip_) if (A == O->Owner_) return false; return true; };
	struct FNear { double Gap; FVector P, N; }; std::vector<std::vector<FNear>> L(At.size()); const auto Keep = [&](UPrimitiveComponent* O, const FTransform* X) { for (size_t i = 0; i < At.size(); ++i) { auto& K = L[i]; if (K.empty()) continue; std::sort(K.begin(), K.end(), [](const FNear& a, const FNear& b) { return a.Gap < b.Gap; }); std::vector<FNear> Good; for (const FNear& n : K) { bool bNew = true; for (const FNear& g : Good) if (((n.P - g.P) | g.N) <= 0.5) { bNew = false; break; } if (bNew) { Good.push_back(n); FContact T; T.Point = X ? X->T + X->R.RotateVector(n.P) : n.P; T.Normal = X ? X->R.RotateVector(n.N) : n.N; T.Gap = n.Gap; T.Other = O; Out.push_back(T); if (Good.size() == 3) break; } } K.clear(); } };
	// Most triangles are thrown out by their plane or their box, for the whole body first and then for each ball.
	// A map's triangle pushes a ball only out of the side its face looks to, like in Unreal. A ball whose middle is behind it goes through.
	// A box is solid all the way through, like in Unreal. A ball whose middle got inside one has to come out again, and not be held by the wall it came through:
	// that wall is still the nearest thing to it, but away from the wall is further in. The whole car leaves by the same side, the one with the shortest way.
	std::vector<char> In(At.size(), 0);
	const auto Inside = [&](const FSolid& S, const FVector& M, const std::vector<FVector>& P, bool bMoves)
	{
		std::fill(In.begin(), In.end(), 0);
		for (const auto& X : S.Boxes)
		{
			std::vector<FVector> Q(P.size()); bool bAny = false; std::vector<char> Here(P.size(), 0);
			for (size_t i = 0; i < P.size(); ++i) { Q[i] = X.R.UnrotateVector(P[i] - X.Center); if (std::abs(Q[i].X) < X.Half.X && std::abs(Q[i].Y) < X.Half.Y && std::abs(Q[i].Z) < X.Half.Z) bAny = Here[i] = 1; }
			if (!bAny) continue;
			const FVector C = X.R.UnrotateVector(M - X.Center); const FVector Ax[3] = { FVector(1, 0, 0), FVector(0, 1, 0), FVector(0, 0, 1) }; double Least = 1e30, Wall = 0; FVector N;
			for (int k = 0; k < 3; ++k)
			{
				const double Half = X.Half | Ax[k], Side = (C | Ax[k]) < 0 ? -1. : 1.;
				// Another car is left upwards or downwards only by one that really is above or below it. Both are flat, so that way would nearly always be the shortest, and press one into the road.
				if (k == 2 && bMoves && std::abs(C.Z) < Half) continue;
				double Way = 0; for (size_t i = 0; i < Q.size(); ++i) Way = std::max(Way, Half + B.Balls[i].R - Side * (Q[i] | Ax[k]));
				if (Way < Least) { Least = Way; Wall = Half; N = Ax[k] * Side; }
			}
			for (size_t i = 0; i < Q.size(); ++i) if (Here[i]) { const double Out = Wall - (Q[i] | N); In[i] = 1; L[i].push_back({ -Out - B.Balls[i].R, X.Center + X.R.RotateVector(Q[i] + N * Out), X.R.RotateVector(N) }); }
		}
	};
	const auto Touch = [&](const FTri& T, const FVector& A, const FVector& N, const FVector3f& Lo, const FVector3f& Hi, const FVector& M, const std::vector<FVector>& P, bool bOneSide)
	{
		if (std::abs((M - A) | N) > E.X) return;
		for (size_t i = 0; i < P.size(); ++i)
		{
			if (In[i]) continue;
			const FVector& X = P[i]; const double r = B.Balls[i].R + Margin; if (std::abs((X - A) | N) > r || X.X + r < Lo.X || X.X - r > Hi.X || X.Y + r < Lo.Y || X.Y - r > Hi.Y || X.Z + r < Lo.Z || X.Z - r > Hi.Z) continue;
			const FVector Q = NearestOnTri(T, X), D = X - Q; const double d = D.Size(); if (d > r || (bOneSide && (D | N) < 0)) continue; L[i].push_back({ d - B.Balls[i].R, Q, d > 1e-4 ? D / d : N });
		}
	};
	const auto Box = [](const FTri& T, FVector3f& Lo, FVector3f& Hi) { Lo = FVector3f(FMath::Min3(T.A.X, T.B.X, T.C.X), FMath::Min3(T.A.Y, T.B.Y, T.C.Y), FMath::Min3(T.A.Z, T.B.Z, T.C.Z)); Hi = FVector3f(FMath::Max3(T.A.X, T.B.X, T.C.X), FMath::Max3(T.A.Y, T.B.Y, T.C.Y), FMath::Max3(T.A.Z, T.B.Z, T.C.Z)); };
	const auto Plane = [](const FTri& T, FVector& A, FVector& N) { A = FVector(T.A); N = (FVector(T.B) - A) ^ (FVector(T.C) - A); const double Len = N.Size(); if (Len < 1e-9) return false; N = N / Len; return true; };
	if (W->Ground_)
	{
		const FTriMesh& Mesh = W->Ground_->Mesh; constexpr double More = 250;
		if (B.HereOf != &Mesh || FMath::Max3(std::abs(Mid.X - B.HereMid.X), std::abs(Mid.Y - B.HereMid.Y), std::abs(Mid.Z - B.HereMid.Z)) + E.X > B.HereFar)
		{
			B.HereOf = &Mesh; B.HereMid = Mid; B.HereFar = E.X + More; B.Here.clear();
			Mesh.Near(Mid - FVector(B.HereFar), Mid + FVector(B.HereFar), [&](int32 i) { FRigid::FHere H; H.Piece = Mesh.Piece[i]; H.Tri = i; if (Plane(Mesh.Tris[i], H.A, H.N)) { Box(Mesh.Tris[i], H.Lo, H.Hi); B.Here.push_back(H); } return true; });
			std::sort(B.Here.begin(), B.Here.end(), [](const FRigid::FHere& a, const FRigid::FHere& b) { return a.Piece != b.Piece ? a.Piece < b.Piece : a.Tri < b.Tri; });
		}
		const FVector Lo = Mid - E, Hi = Mid + E;
		for (size_t a = 0; a < B.Here.size();)
		{
			const int32 K = B.Here[a].Piece; UPrimitiveComponent* O = W->GroundParts_[K]; int8 Ok = -1;
			for (; a < B.Here.size() && B.Here[a].Piece == K; ++a)
			{
				const FRigid::FHere& H = B.Here[a]; if (Ok == 0 || H.Lo.X > Hi.X || H.Hi.X < Lo.X || H.Lo.Y > Hi.Y || H.Hi.Y < Lo.Y || H.Lo.Z > Hi.Z || H.Hi.Z < Lo.Z) continue;
				if (Ok < 0 && !(Ok = !W->GroundLoose_[K] && Blocks(O))) continue; Touch(Mesh.Tris[H.Tri], H.A, H.N, H.Lo, H.Hi, Mid, At, Mesh.OneSide(K));
			}
			if (Ok > 0) Keep(O, nullptr);
		}
	}
	const auto Test = [&](const FTri& T, const FVector& M, const std::vector<FVector>& P, bool bOneSide) { FVector A, N; FVector3f Lo, Hi; if (!Plane(T, A, N)) return; Box(T, Lo, Hi); Touch(T, A, N, Lo, Hi, M, P, bOneSide); };
	for (UPrimitiveComponent* O : W->Solids_)
	{
		if (!O->bSolidStale_ && !O->Solid_) continue; const FSolid* S = O->Solid(); if (!S) continue; const double R = S->Reach + E.X; UPrimitiveComponent* By = Mover(O); const FTransform X = Really(O, By); if (FVector::DistSquared(X.T, Mid) > R * R || !Blocks(O)) continue; std::vector<FVector> P(At.size()); for (size_t i = 0; i < P.size(); ++i) P[i] = X.R.UnrotateVector(At[i] - X.T); const FVector M = X.R.UnrotateVector(Mid - X.T);
		Inside(*S, M, P, By != nullptr);
		if (S->Mesh) S->Mesh->Near(M - E, M + E, [&](int32 i) { Test(S->Mesh->Tris[i], M, P, S->Mesh->bOneSide); return true; }); for (const auto& K : S->Capsules) for (size_t i = 0; i < P.size(); ++i) { const FVector Q = NearestOnLine(K.A, K.B, P[i]), D = P[i] - Q; const double d = D.Size(), g = d - K.R - B.Balls[i].R; if (g < Margin) { const FVector N = d > 1e-4 ? D / d : FVector(0, 0, 1); L[i].push_back({ g, Q + N * K.R, N }); } } Keep(O, &X);
	}
}
void UWorld::Physics_(double Dt)
{
	constexpr double Step = 0.008333; PhysicsLeft_ += FMath::Min(Dt, 0.05); struct FBump { UPrimitiveComponent* C, * O; FVector J; FHitResult H; }; std::vector<FBump> Bumps; std::vector<UPrimitiveComponent*> Bodies; for (UPrimitiveComponent* C : Solids_) if (C->Rigid) { Bodies.push_back(C); if (C->BodyInstance.bStale_) C->Weigh_(); FRigid& B = *C->Rigid; B.Linear = C->BodyInstance.LinearDamping; B.Angular = C->BodyInstance.AngularDamping; B.MaxSpin = C->BodyInstance.MaxSpin_; if (C->Phys_) { B.Friction = C->Phys_->Friction; B.Bounce = C->Phys_->Restitution; } }
	while (PhysicsLeft_ >= Step - 1e-6)
	{
		PhysicsLeft_ -= Step; PhysicsTime_ += Step; for (size_t i = 0; i < Actors_.size(); ++i) if (Actors_[i]->bAsyncPhysicsTickEnabled && !Actors_[i]->bGoing_ && Actors_[i]->bBegun_) Actors_[i]->AsyncPhysicsTickActor(float(Step), float(PhysicsTime_));
		for (UPrimitiveComponent* C : Bodies)
		{
			FRigid& B = *C->Rigid; if (C->On_ == ECollisionEnabled::NoCollision) { B.Forces(Step); B.Move(Step); continue; } B.Forces(Step); std::vector<FContact> L; Contacts(this, C, B, Step, L); for (FContact& K : L) if (K.Other) if (UPrimitiveComponent* By = Mover(K.Other)) K.Mate = By->Rigid.get(); if (!L.empty()) B.Solve(L, Step); B.Move(Step); if (GPairPushes) for (const FContact& K : L) if (K.Mate && K.Push > 0) GPairPushes->push_back({ C, K.Other, K.Normal * K.Push });
			std::map<UPrimitiveComponent*, FBump> By; std::vector<UPrimitiveComponent*> Order; for (const FContact& K : L) if (K.Push > 0) { auto [It, bNew] = By.try_emplace(K.Other); FBump& U = It->second; if (bNew) { Order.push_back(K.Other); U.C = C; U.O = K.Other; } U.J += K.Normal * K.Push; if (bNew || K.Push > U.H.PenetrationDepth) { U.H.PenetrationDepth = float(K.Push); U.H.ImpactPoint = U.H.Location = K.Point; U.H.ImpactNormal = U.H.Normal = K.Normal; U.H.Comp_ = K.Other; U.H.bBlockingHit = 1; } } for (UPrimitiveComponent* O : Order) { const FBump& U = By[O]; Bumps.push_back(U); if (O->Rigid) { FBump X = U; X.C = O; X.O = C; X.J = -U.J; X.H.ImpactNormal = X.H.Normal = -U.H.Normal; X.H.Comp_ = C; Bumps.push_back(X); } }
		}
		for (UPrimitiveComponent* C : Bodies) if (C->Rigid) C->Rigid->Remember();
	}
	bByPhysics = true; for (UPrimitiveComponent* C : Bodies) if (C->Rigid) C->Rigid->Look(FMath::Clamp(PhysicsLeft_ / Step, 0., 1.)), C->SetWorld_(FTransform(C->Rigid->Seen.R, C->Rigid->Seen.X, C->GetComponentScale()), ETeleportType::None); bByPhysics = false;
	for (FBump& U : Bumps) if (U.C->bNotify_ || U.C->BodyInstance.bNotifyRigidBodyCollision) if (!U.C->bGarbage_ && !U.O->bGarbage_) { U.H.PenetrationDepth = 0; U.C->OnComponentHit.Broadcast(U.C, U.O->Owner_, U.O, U.J, U.H); }
}
UPhysicalMaterial* UPhysicalMaterial::Of_(int S) { static UPhysicalMaterial* L[10] = {}; auto& M = L[S + 1]; if (!M) { M = NewObject<UPhysicalMaterial>(); M->SurfaceType = EPhysicalSurface(S < 0 ? 0 : S + 1); } return M; }

// ---- the rest
/** One package for everything, so that code that asks for an object's file gets a name instead of nothing. */
UPackage* UObjectBase_::GetOutermost() const { static UPackage* P = nullptr; if (!P) P = NewObject<UPackage>(); return P; }
UWorld* UWorldSubsystem::GetWorld() const { return Cast<UWorld>(Outer_); } UGameInstance* UGameInstanceSubsystem::GetGameInstance() const { return Cast<UGameInstance>(Outer_); }
USubsystem* UGameInstance::Sub_(UClass* C) { for (USubsystem* S : Subs_) if (S->IsA(C)) return S; USubsystem* S = static_cast<USubsystem*>(NewObject_(C, this, NAME_None, RF_NoFlags)); Subs_.push_back(S); FSubsystemCollectionBase B; S->Initialize(B); return S; }
UGameUserSettings* UGameUserSettings::GetGameUserSettings() { static UGameUserSettings* S = NewObject<UGameUserSettings>(); return S; }
UTexture2D* UTexture2D::CreateTransient(int32 X, int32 Y, EPixelFormat F, const FName N) { UTexture2D* T = NewObject<UTexture2D>(nullptr, N); T->Data_.SizeX = X; T->Data_.SizeY = Y; FTexture2DMipMap M; M.SizeX = X; M.SizeY = Y; M.BulkData.B.resize(size_t(X) * Y * (F == PF_A32B32G32R32F ? 16 : F == PF_FloatRGBA ? 16 : /* our half floats are whole ones */ F == PF_G8 ? 1 : 4)); T->Data_.Mips.Add(MoveTemp(M)); return T; }
