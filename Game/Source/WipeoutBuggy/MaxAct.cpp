// Max Volume, the motivational speaker who really is a loudspeaker. He never shoots. Towers near him hit harder, and he throws tapes onto your roof for the ones he can't reach. Follows docs/max-volume.md.
#include "MaxAct.h"
#include "TowerSquares.h"
#include "BuggyPawn.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/StaticMesh.h"
#include "FxField.h"
#include "GameData.h"
#include "InstancePool.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "MergedTowers.h"
#include "PhoneRealCpu.h"
#include "RoundGame.h"
#include "TowerAct.h"
#include "TowerActor.h"
#include "ViewCull.h"

namespace
{
	const FLinearColor Suit(0.32f, 0.58f, 0.86f), SuitDark(0.1f, 0.22f, 0.42f), Gold(0.95f, 0.6f, 0.08f), Towel(0.92f, 0.9f, 0.84f), Wood(0.2f, 0.09f, 0.035f), Dark(0.015f, 0.015f, 0.02f), Orange(0.9f, 0.3f, 0.04f);
	/** Seconds into his moves: the tape leaves his hand and lands on your roof, and the needle hits MAX. The last two come from the sounds. */
	constexpr float Leaves = 0.5f, Lands = 0.95f, NeedleHits = 1.15f;
	/** He waits for a crowd before he turns all the way up, and for a small one before a podcast. */
	constexpr int32 LoudCrowd = 8, PodcastCrowd = 4;
	/** A tower without a range of its own counts who is this close, in cm. */
	constexpr float NoRange = 4000.f;

	/** Where a sweatband sits on a tower's head: which part carries it, the middle and the radii in metres in the art's axes, half its height, and how far it is tipped. Measured on the real models, tier 0 and both tier 6. */
	struct FPlace { FName Tower, Part; FVector At, Size; float Tip = 0.f; };
	const FPlace Places[] = {
		{ "WaterCannon", "03_Riptide_nozzle_X", FVector(0, 0.2, 0.3), FVector(2, 2, 0.5), 90.f }, // around the barrel
		{ "Freezer", "Core_Penguin_Yaw", FVector(0, -0.23, 5.08), FVector(2.92, 2.35, 0.45) },
		{ "GiantFan", "GF_Tilt", FVector(0, -1.3, 8.6), FVector(2.4, 1.1, 0.45) }, // above both eyes
		{ "LightningTower", "LW_Head", FVector(0, 0.09, 3.22), FVector(2.38, 2.45, 0.45) },
		{ "RampTower", "KK_Head", FVector(0, 0.1, 1.95), FVector(1.55, 1.6, 0.4) },
		{ "Decoy", "BP_Body", FVector(0, -0.05, 9.75), FVector(3.3, 3.35, 0.45) },
		{ "Whirlpool", "GU_Lid", FVector(0, -2.98, 1.95), FVector(2.6, 2.7, 0.45) },
		{ "Whirlpool", "C3_Lid_L", FVector(0, -2.97, 1.95), FVector(2.58, 2.68, 0.45) },
		{ "Whirlpool", "C3_Lid_R", FVector(0, -2.97, 1.95), FVector(2.58, 2.68, 0.45) },
		{ "Lighthouse", "GL_Pitch", FVector(0, 0, 1.6), FVector(1.95, 1.95, 0.45) },
		{ "LifeguardPost", "LP_Head", FVector(0, -0.8, 1.85), FVector(1.25, 1.8, 0.4) },
		{ "UrchinNursery", "AO_Body", FVector(0, -0.35, 5.75), FVector(1.95, 1.95, 0.45), -22.8f }, // from her model's guide, not measured
		{ "Signpost", "NB_Head", FVector(0, -0.05, 1.7), FVector(1.08, 1.08, 0.28), 4.f }, // his tusk comes out in the middle
		{ "HermitCrab", "HC_Stalk_R", FVector(-0.24, -0.76, 4.05), FVector(1.04, 1.04, 0.26), 6.f }, // around his right eye. He has two heads, so to speak
		{ "Bank", "CL_Hat", FVector(0, 0, 0.12), FVector(1.0, 1.0, 0.24) }, // around the brim of her hat
		{ "Bank", "S3_Hat", FVector(0, 0, 0.12), FVector(1.0, 1.0, 0.24) },
		{ "ShirtCannon", "TT_Head", FVector(0, 0.05, 1.25), FVector(1.6, 1.6, 0.4), 19.f }, // below the visor, from his model's guide
	};

	/** The sheets of his flip chart. */
	const TCHAR* SheetFor(FName Tower)
	{
		static const TMap<FName, const TCHAR*> Sheets = {
			{ "WaterCannon", TEXT("YOU'RE NOT\nLEAKING.\nYOU'RE\nGENEROUS.") }, { "Freezer", TEXT("YOU ARE NOT\nA FREEZER.\nYOU ARE\nA WINNER.") }, { "GiantFan", TEXT("BE YOUR OWN\nBIGGEST FAN.") },
			{ "LightningTower", TEXT("YOU'RE\nELECTRIFYING.\nPLEASE\nSTAND BACK.") }, { "Decoy", TEXT("BE\nYOURSELF.") }, { "Whirlpool", TEXT("LET IT\nALL GO.") }, { "RampTower", TEXT("THAT WAS\nA TEN.") },
			{ "Lighthouse", TEXT("I SEE YOU\nTOO.") }, { "LifeguardPost", TEXT("YOU MAY\nRUN.") }, { "UrchinNursery", TEXT("LET THEM\nSLEEP. YOU\nDID ENOUGH.") }, { "HermitCrab", TEXT("HOME IS\nWHERE YOU\nSTAND.") },
			{ "ShirtCannon", TEXT("THERE IS\nNO I IN\nTEAM TANK.") }, { "Signpost", TEXT("YOU'RE NOT\nLOST. YOU'RE\nEXPLORING.") }, { "Bank", TEXT("YOU CAN'T\nSPEND LOVE.\nOR CAN YOU?") } };
		const TCHAR* const* S = Sheets.Find(Tower);
		return S ? *S : TEXT("YOU'RE DOING\nGREAT, MAX.");
	}

	/** The sheets his model brings along. All of them hang in the same place, so only one may show. The first is for nobody, and for towers that have none of their own. */
	const TPair<FName, FName> Drawn[] = { { NAME_None, "MV_Sheet_Nobody" }, { "WaterCannon", "MV_Sheet_Riptide" }, { "Freezer", "MV_Sheet_BrainFreeze" }, { "GiantFan", "MV_Sheet_Gusto" }, { "LightningTower", "MV_Sheet_Livewire" },
		{ "Decoy", "MV_Sheet_BigPhony" }, { "Whirlpool", "MV_Sheet_Gurgle" }, { "RampTower", "MV_Sheet_Kicker" }, { "Lighthouse", "MV_Sheet_Glare" }, { "LifeguardPost", "MV_Sheet_Whistler" } };
	int32 DrawnFor(FName Tower) { for (int32 i = 1; i < UE_ARRAY_COUNT(Drawn); ++i) if (Drawn[i].Key == Tower) return i; return 0; }

	UStaticMesh* CachedShape(const TCHAR* Shape)
	{
		static TMap<FName, TWeakObjectPtr<UStaticMesh>> Shapes;
		const FName ShapeKey(Shape);
		if (const TWeakObjectPtr<UStaticMesh>* Found = Shapes.Find(ShapeKey))
		{
			if (UStaticMesh* Existing = Found->Get()) return Existing;
		}
		UStaticMesh* Loaded = Cast<UStaticMesh>(FSoftObjectPath(FString::Printf(TEXT("/Engine/BasicShapes/%s.%s"), Shape, Shape)).TryLoad());
		if (Loaded) Shapes.Add(ShapeKey, Loaded);
		return Loaded;
	}

	UMaterialInterface* CachedAtlas()
	{
		static TWeakObjectPtr<UMaterialInterface> Atlas;
		if (!Atlas.IsValid()) Atlas = Cast<UMaterialInterface>(FSoftObjectPath(TEXT("/Game/Art/Materials/M_Atlas.M_Atlas")).TryLoad());
		return Atlas.Get();
	}

	/** A plain shape of the engine in one color. */
	UStaticMeshComponent* Plain(AActor& Owner, USceneComponent* On, const TCHAR* Shape, const FLinearColor& Color, float Rough = 0.6f, UMaterialInterface* SharedMat = nullptr)
	{
		UStaticMeshComponent* S = NewObject<UStaticMeshComponent>(&Owner);
		S->SetStaticMesh(CachedShape(Shape));
		if (SharedMat)
		{
			S->SetMaterial(0, SharedMat);
		}
		else if (UMaterialInterface* Paint = CachedAtlas())
		{
			UMaterialInstanceDynamic* M = UMaterialInstanceDynamic::Create(Paint, S);
			M->SetVectorParameterValue("Tint", Color);
			M->SetScalarParameterValue("Rough", Rough);
			S->SetMaterial(0, M);
		}
		S->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		S->SetGenerateOverlapEvents(false);
		S->SetCanEverAffectNavigation(false);
		S->SetMobility(EComponentMobility::Movable);
		S->SetupAttachment(On);
		S->RegisterComponent();
		return S;
	}
	void Paint(UStaticMeshComponent* S, const FLinearColor& Color) { if (UMaterialInstanceDynamic* M = Cast<UMaterialInstanceDynamic>(S->GetMaterial(0))) M->SetVectorParameterValue("Tint", Color); }

	const FName PepRadiusName("PepRadius"), PepDamageName("PepDamage"), RamName("Ram"), TrickName("Trick"), AssistShareName("TowerAssistShare");
	bool Talks(const ATowerActor& T) { return T.Stat(PepRadiusName) > 0.f; }

	/** What one tape does, as it was when he threw it. */
	struct FTape { float Damage = 0.f, Rate = 0.f, Seconds = 0.f, Close = 0.f; TWeakObjectPtr<ATowerActor> From; };
	struct FTalker { TWeakObjectPtr<ATowerActor> Who; double LoudFrom = 0, LoudUntil = 0; float LoudBy = 0.f; };
	struct FBand { const FPlace* Place = nullptr; int32 HeadIdx = INDEX_NONE; TWeakObjectPtr<UStaticMeshComponent> Cloth, Stripe; FTransform LastHeadTf = FTransform::Identity; float LastWide = -1.f, LastUp = -1.f; };
	/** A tower and everything Max has to do with it. */
	struct FListener
	{
		TWeakObjectPtr<ATowerActor> Who;
		FTape Tape;
		double Until = 0;
		TArray<FBand> Bands;
		bool bMade = false, bOn = false;
		float Grow = 0.f, Hop = 0.f, By = 0.f;
	};
	/** How much harder a tower hits right now, thanks to whom, and whether one of him stands close enough. */
	struct FHeard { float By = 0.f; ATowerActor* From = nullptr; bool bNear = false, bLoud = false; };
	/** Everything of him that belongs to the round. */
	struct FStage
	{
		TWeakObjectPtr<const ARoundGame> Round;
		int32 Serial = -1;
		TArray<FTalker> Talkers;
		TArray<FListener> Listeners;
		/** On your roof. */
		FTape Cargo;
		int32 Tapes = 0;
		double LandsAt = 0;
		TArray<TWeakObjectPtr<UStaticMeshComponent>> OnRoof;
		TWeakObjectPtr<UMaterialInstanceDynamic> ClothMat, StripeMat;
		TWeakObjectPtr<UInstancedStaticMeshComponent> BandClothComp, BandStripeComp;
		FInstancePool BandClothPool, BandStripePool;
		/** Your own weapons after a stop. */
		double CarUntil = 0;
		float CarBy = 0.f;
		/** A tape started since the last step. */
		bool bRelink = false;
		double Gained = 0, Done = 0;
		int32 Handed = 0;
		uint32 Rev = 0;
		mutable double HeardNow = -1.0;
		mutable uint32 HeardRev = 0;
		mutable uint64 HeardSig = 0;
		mutable float HeardFar = -1.f, HeardNear = -1.f, HeardTape = -1.f;
		mutable TWeakObjectPtr<const ATowerActor> HeardTower;
		mutable TWeakObjectPtr<ATowerActor> HeardFrom;
		mutable bool bHeardHadFrom = false;
		mutable bool bHeardTalks = false;
		mutable FVector HeardLoc = FVector::ZeroVector;
		mutable FHeard HeardVal;
		struct FTalkerSnap { TWeakObjectPtr<ATowerActor> Who; FVector Loc = FVector::ZeroVector; float ReachCm = 0.f; float Add = 0.f; bool bLoud = false; };
		struct FHeardEntry { FVector Loc = FVector::ZeroVector; FHeard Val; TWeakObjectPtr<ATowerActor> From; bool bHadFrom = false; };
		mutable double SnapNow = -1.0;
		mutable uint32 SnapRev = 0;
		mutable uint64 SnapSig = 0;
		mutable float SnapFar = -1.f, SnapNear = -1.f, SnapTape = -1.f, SnapFarPct = -2.f;
		mutable bool bSnapSquaresOn = false;
		mutable TArray<FTalkerSnap> Snaps;
		mutable TMap<const ATowerActor*, FHeardEntry> HeardByTower;
	};
	FStage StageNow;
	void StartOver(FStage& S, const ARoundGame& R);
	/** Only one round is played at a time. */
	FStage& StageOf(const ARoundGame& R)
	{
		if (StageNow.Round.Get() != &R) { StageNow = FStage(); StageNow.Round = &R; StageNow.Serial = R.Serial; }
		else if (StageNow.Serial != R.Serial) { StageNow.Serial = R.Serial; StartOver(StageNow, R); }
		return StageNow;
	}

	FListener& ListenerOf(FStage& S, ATowerActor& T)
	{
		if (FListener* L = S.Listeners.FindByPredicate([&T](const FListener& X) { return X.Who.Get() == &T; })) return *L;
		FListener& New = S.Listeners.AddDefaulted_GetRef();
		New.Who = &T;
		return New;
	}
	const FListener* Listening(const FStage& S, const ATowerActor& T, double Now) { return S.Listeners.FindByPredicate([&T, Now](const FListener& X) { return X.Who.Get() == &T && Now < X.Until; }); }

	uint64 MixFloatBits(float V)
	{
		uint32 Bits = 0;
		FMemory::Memcpy(&Bits, &V, sizeof(Bits));
		return uint64(Bits);
	}

	uint64 MixDoubleBits(double V)
	{
		uint64 Bits = 0;
		FMemory::Memcpy(&Bits, &V, sizeof(Bits));
		return Bits;
	}

	uint64 TalkerStateSig(const FStage& S, double Now)
	{
		uint64 Sig = uint64(S.Talkers.Num()) * 0x9E3779B97F4A7C15ull;
		for (const FTalker& K : S.Talkers)
		{
			const ATowerActor* M = K.Who.Get();
			const bool bLoud = Now >= K.LoudFrom && Now < K.LoudUntil;
			uint64 Bits = M ? (uint64(M->IsKnockedOut() ? 1 : 0) | (uint64(M->Tier[0] & 0xF) << 1) | (uint64(M->Tier[1] & 0xF) << 5)) : 0x200ull;
			if (bLoud) Bits |= 0x400ull;
			Sig = (Sig * 0xBF58476D1CE4E5B9ull) ^ Bits;
			if (M && !M->IsKnockedOut())
			{
				const FVector MLoc = M->GetActorLocation();
				Sig = (Sig * 0xBF58476D1CE4E5B9ull) ^ MixDoubleBits(MLoc.X);
				Sig = (Sig * 0xBF58476D1CE4E5B9ull) ^ MixDoubleBits(MLoc.Y);
				Sig = (Sig * 0xBF58476D1CE4E5B9ull) ^ (MixFloatBits(M->Stat(PepRadiusName)) | (MixFloatBits(M->Stat(PepDamageName)) << 32));
				Sig = (Sig * 0xBF58476D1CE4E5B9ull) ^ MixFloatBits(TowerSquares::Farther(*M));
				if (bLoud) Sig = (Sig * 0xBF58476D1CE4E5B9ull) ^ MixFloatBits(K.LoudBy);
			}
		}
		return Sig;
	}

	void RefreshSnaps(const FStage& S, double Now, uint64 Sig)
	{
		const float FarPct = TowerSquares::Percent[TowerSigns::Far];
		if (S.SnapNow == Now && S.SnapRev == S.Rev && S.SnapSig == Sig && S.SnapFar == FMax::Far && S.SnapNear == FMax::Near && S.SnapTape == FMax::Tape
			&& S.bSnapSquaresOn == TowerSquares::bOn && S.SnapFarPct == FarPct)
		{
			return;
		}
		S.SnapNow = Now; S.SnapRev = S.Rev; S.SnapSig = Sig; S.SnapFar = FMax::Far; S.SnapNear = FMax::Near; S.SnapTape = FMax::Tape;
		S.bSnapSquaresOn = TowerSquares::bOn; S.SnapFarPct = FarPct;
		S.Snaps.Reset();
		S.HeardByTower.Reset();
		for (const FTalker& K : S.Talkers)
		{
			ATowerActor* M = K.Who.Get();
			if (!M || M->IsKnockedOut()) continue;
			FStage::FTalkerSnap Snap;
			Snap.Who = M;
			Snap.Loc = M->GetActorLocation();
			Snap.ReachCm = M->Stat(PepRadiusName) * FMax::Far * TowerSquares::Farther(*M);
			Snap.bLoud = Now >= K.LoudFrom && Now < K.LoudUntil;
			Snap.Add = (M->Stat(PepDamageName) + (Snap.bLoud ? K.LoudBy : 0.f)) * FMax::Near / 100.f;
			S.Snaps.Add(Snap);
		}
	}

	/** With To and Round: against this surfer, when somebody who cheers stands on a special square. Then nothing is remembered. */
	FHeard Hear(const FStage& S, const ATowerActor& T, double Now, const ARoundGame* Round = nullptr, const FSurfer* To = nullptr)
	{
		FHeard H;
		if (S.Talkers.IsEmpty() && S.Listeners.IsEmpty()) return H;
		const FVector TLoc = T.GetActorLocation();
		const bool bTalksT = Talks(T);
		const uint64 Sig = TalkerStateSig(S, Now);
		if (FPhoneRealCpu::HotNames())
		{
			RefreshSnaps(S, Now, Sig);
			if (!To)
			{
				if (const FStage::FHeardEntry* Entry = S.HeardByTower.Find(&T); Entry && Entry->Loc == TLoc && (!Entry->bHadFrom || Entry->From.IsValid()))
				{
					FHeard Out = Entry->Val;
					Out.From = Entry->bHadFrom ? Entry->From.Get() : nullptr;
					return Out;
				}
			}
			if (!bTalksT)
			{
				float Best = 0.f;
				const auto Take = [&H, &Best, Round, To](float By, ATowerActor* From, bool bLoud)
				{
					if (To && Round && From) By *= TowerSquares::Grip(*Round, *To, From->Index);
					if (By <= 0.f) return;
					if (By > Best) { Best = By; H.From = From; H.bLoud = bLoud; H.By = Best; }
				};
				for (const FStage::FTalkerSnap& Snap : S.Snaps)
				{
					if (FVector::Dist2D(Snap.Loc, TLoc) > Snap.ReachCm) continue;
					ATowerActor* M = Snap.Who.Get();
					if (!M) continue;
					H.bNear = true;
					Take(Snap.Add, M, Snap.bLoud);
				}
				if (const FListener* L = Listening(S, T, Now)) Take(L->Tape.Damage * FMax::Tape / 100.f, L->Tape.From.Get(), false);
			}
			if (!To)
			{
				FStage::FHeardEntry& Entry = S.HeardByTower.FindOrAdd(&T);
				Entry.Loc = TLoc;
				Entry.Val = H;
				Entry.Val.From = nullptr;
				Entry.From = H.From;
				Entry.bHadFrom = H.From != nullptr;
			}
			return H;
		}
		if (!To && S.HeardTower.Get() == &T && S.bHeardTalks == bTalksT
			&& (!S.bHeardHadFrom || S.HeardFrom.IsValid())
			&& S.HeardNow == Now && S.HeardRev == S.Rev && S.HeardSig == Sig
			&& S.HeardFar == FMax::Far && S.HeardNear == FMax::Near && S.HeardTape == FMax::Tape
			&& S.HeardLoc == TLoc)
		{
			FHeard Out = S.HeardVal;
			Out.From = S.bHeardHadFrom ? S.HeardFrom.Get() : nullptr;
			return Out;
		}
		if (!bTalksT) // he motivates neither himself nor another one of him
		{
			float Best = 0.f;
			const auto Take = [&H, &Best, Round, To](float By, ATowerActor* From, bool bLoud)
			{
				if (To && Round && From) By *= TowerSquares::Grip(*Round, *To, From->Index);
				if (By <= 0.f) return;
				if (By > Best) { Best = By; H.From = From; H.bLoud = bLoud; H.By = Best; }
			};
			for (const FTalker& K : S.Talkers)
			{
				ATowerActor* M = K.Who.Get();
				if (!M || M->IsKnockedOut()) continue;
				const float ReachCm = M->Stat(PepRadiusName) * FMax::Far * TowerSquares::Farther(*M);
				if (FVector::Dist2D(M->GetActorLocation(), TLoc) > ReachCm) continue;
				H.bNear = true;
				const bool bLoud = Now >= K.LoudFrom && Now < K.LoudUntil;
				Take((M->Stat(PepDamageName) + (bLoud ? K.LoudBy : 0.f)) * FMax::Near / 100.f, M, bLoud);
			}
			if (const FListener* L = Listening(S, T, Now)) Take(L->Tape.Damage * FMax::Tape / 100.f, L->Tape.From.Get(), false);
		}
		if (To) return H;
		S.HeardTower = &T; S.HeardFrom = H.From; S.bHeardHadFrom = H.From != nullptr; S.bHeardTalks = bTalksT;
		S.HeardNow = Now; S.HeardRev = S.Rev; S.HeardSig = Sig;
		S.HeardFar = FMax::Far; S.HeardNear = FMax::Near; S.HeardTape = FMax::Tape;
		S.HeardLoc = TLoc; S.HeardVal = H; S.HeardVal.From = nullptr;
		return H;
	}

	/** A tower gets a tape. A better one that is already playing stays in. */
	void Give(FStage& S, const ARoundGame& R, ATowerActor& T, const FTape& Tape, float Seconds)
	{
		const double Now = R.Crowd()->Clock(), Until = Now + Seconds * FMax::Length / 100.f;
		FListener& L = ListenerOf(S, T);
		const bool bPlays = Now < L.Until;
		++S.Handed; ++S.Rev; S.bRelink = true;
		if (bPlays && L.Tape.Damage > Tape.Damage) return;
		L.Until = bPlays && L.Tape.Damage == Tape.Damage ? FMath::Max(L.Until, Until) : Until;
		L.Tape = Tape;
	}
}

class FMaxAct : public FTowerAct
{
public:
	using FTowerAct::FTowerAct;

	virtual void Begin() override { bStands = true; Say("MaxTalks", 2.f); SayTime = 0.f; }

	virtual void TiersChanged() override
	{
		++StageOf(R).Rev;
		if (T.Pieces.IsEmpty()) Dress();
		T.SetBlock(400.f);
		Girth = 520.f;
		Loop("Idle");
		if (bStands) { Say("MaxTalks", 2.f); SayTime = 0.f; }
		// Right from the start, also on the see-through preview and before his first move. They all still belong to these tiers, so his one-piece mesh stays the same.
		for (int32 i = 0; i < UE_ARRAY_COUNT(Drawn); ++i)
			if (const int32 P = Piece(Drawn[i].Value); P != INDEX_NONE)
			{
				T.Pieces[P].bSeen = T.Pieces[P].bTierSeen && i == Open;
				if (!T.IsInstanced() && T.Pieces[P].Part) T.Pieces[P].Part->SetVisibility(T.Pieces[P].bSeen, false);
			}
	}

	virtual void KnockedOut(bool bOut) override
	{
		if (!bOut) { ++StageOf(R).Rev; R.Noise2D("MaxRevives"); Play("Revive"); SayTime = 0.f; return; }
		R.Noise2D("MaxOut");
		Play("KnockedOut");
		if (FTalker* K = Mine()) { K->LoudUntil = 0; ++StageOf(R).Rev; }
		Meets.Reset(); PointTime = ThrowTime = LoudTime = -1.f;
	}

	/** Somebody near him got a sweatband. YOU! */
	void Meet(ATowerActor& O) { if (Meets.Num() < 4) Meets.AddUnique(&O); }

	virtual void Think(float Dt, TArray<FSurfer*>& InRange) override
	{
		const double Now = C->Clock();
		FStage& S = StageOf(R);

		// ---- all the way up
		const bool bLoud = FMax::bLoud;
		FMax::bLoud = false;
		if (bLoud || (T.Stat("KeynoteEvery") > 0.f && C->Alive() > LoudCrowd && T.Every("keynote", T.Stat("KeynoteEvery") * FMax::LoudEvery / 100.f)))
			if (FTalker* K = Mine())
			{
				// The needle needs a moment to climb. Then it stays up for the whole time.
				K->LoudFrom = Now + NeedleHits; K->LoudUntil = K->LoudFrom + T.Stat("KeynoteSeconds", 6.f); K->LoudBy = T.Stat("KeynoteDamage", 0.6f);
				++S.Rev;
				++S.Rev;
				LoudTime = 0.f; Loudest = NeedleHits + T.Stat("KeynoteSeconds", 6.f);
				Play("Keynote"); R.Noise2D("MaxKeynote");
			}

		// ---- a tape for the busiest tower, all by himself
		if (T.Stat("PodcastEvery") > 0.f && C->Alive() > PodcastCrowd && T.Every("podcast", T.Stat("PodcastEvery")))
		{
			ATowerActor* Busiest = nullptr;
			int32 Most = 0;
			for (ATowerActor* O : R.AllTowers())
			{
				if (Talks(*O) || O->IsKnockedOut() || Listening(S, *O, Now)) continue;
				const FVector P = O->GetActorLocation();
				const float Range = O->Range();
				int32 N = 0;
				C->Near(FVector2f(P.X, P.Y), Range > 0.f ? Range : NoRange * O->Reach, [&N](FSurfer&) { ++N; });
				if (N > Most) { Most = N; Busiest = O; }
			}
			if (Busiest)
			{
				Give(S, R, *Busiest, Tape(), T.Stat("TapeSeconds"));
				Say("MaxPodcast", 0.f); R.Noise("MaxTapePlays", Busiest->GetActorLocation());
				Meet(*Busiest);
			}
		}
		if (FMax::bEverybody) { FMax::bEverybody = false; OnAir(FMath::Max(T.Stat("LiveSeconds"), 12.f)); }
		if (FMax::bTurn) { FMax::bTurn = false; Seen = nullptr; Sheet = Drawn[(DrawnFor(Sheet) + 1) % UE_ARRAY_COUNT(Drawn)].Key; }

		// ---- whom he looks at
		if (PointTime < 0.f && LoudTime < 0.f && Meets.Num())
		{
			const TWeakObjectPtr<ATowerActor> Next = Meets[0];
			Meets.RemoveAt(0);
			if (ATowerActor* O = Next.Get()) { LookAt(*O); PointTime = 0.f; Play("Point"); Say("MaxPoints", 1.f); }
		}
		if (PointTime < 0.f && LoudTime < 0.f && T.Every("chat", 9.f))
		{
			// Somebody else gets a new sheet now and then.
			TArray<ATowerActor*> Near;
			for (ATowerActor* O : R.AllTowers()) if (!Talks(*O) && !O->IsKnockedOut() && FVector::Dist2D(O->GetActorLocation(), T.GetActorLocation()) <= FMax::Reach(T)) Near.Add(O);
			if (Near.Num()) LookAt(*Near[T.Dice.RandHelper(Near.Num())]);
			else { Sheet = NAME_None; Seen = nullptr; }
			if (C->Alive()) { SayTime = 0.f; Say("MaxTalks", 20.f); }
		}
	}

	virtual void MeetCar(float Dt, ABuggyPawn& Car) override
	{
		const FVector At = Car.GetActorLocation();
		const double Away = FVector::Dist2D(At, T.GetActorLocation());
		if (Away < 2000. && T.Every("hello", 25.f)) { Say("MaxTalks", 0.f); SayTime = 0.f; }

		const bool bAsked = FMax::bThrow;
		FMax::bThrow = false;
		if (!bAsked && (Away > T.Stat("TapeReach") * FMax::Pass || R.GetPhase() != ERoundPhase::Fighting || !C->Alive())) return;
		if (!bAsked && !T.Every("tape", T.Stat("TapeEvery") * FMax::StopEvery / 100.f)) return;

		// A stop fills the roof up, it never adds.
		const double Now = C->Clock();
		FStage& S = StageOf(R);
		S.Cargo = Tape();
		S.Tapes = FMath::Max(FMath::RoundToInt(T.Stat("TapeCount")), 1);
		S.LandsAt = Now + Lands;
		if (T.Stat("CarPep") > 0.f) { S.CarBy = T.Stat("CarPep"); S.CarUntil = Now + T.Stat("CarPepSeconds"); }
		ThrowTime = 0.f;
		Play("TapeThrow"); Say("MaxTapeThrow", 0.f);
		if (T.Stat("LiveSeconds") > 0.f && T.Every("live", T.Stat("LiveEvery"))) OnAir(T.Stat("LiveSeconds"));
	}

	FTalker* Mine() const { return StageOf(R).Talkers.FindByPredicate([this](const FTalker& K) { return K.Who.Get() == &T; }); }

	virtual bool NeedsRange() const override { return false; }

protected:
	virtual bool KeepShapeWhenOffscreen() const override { return ThrowTime >= 0.f; }

	/** The old sheet is gone the moment his hand is there. */
	virtual void OnEvent(FName Move, FName Event) override { if (Move == "Flip" && Event == "new_sheet_visible") Open = DrawnFor(Sheet); }

	virtual void Shape(float Dt) override
	{
		const auto Run = [Dt](float& Time, float Long) { if (Time >= 0.f && (Time += Dt) >= Long) Time = -1.f; };
		Run(SayTime, 2.6f); Run(PointTime, 1.3f); Run(ThrowTime, 1.1f); Run(LoudTime, Loudest);
		Beat += Dt;
		const bool bOut = T.IsKnockedOut();
		Sunk = FMath::FInterpConstantTo(Sunk, bOut ? 1.f : 0.f, Dt, bOut ? 0.3f : 1.6f);

		// ---- the tape in the air
		if (ThrowTime >= Leaves && ThrowTime < Lands && R.Car())
		{
			if (!Flying) { Flying = Cassette(T, T.GetRootComponent(), true); T.Keep(Flying); }
			const float Q = (ThrowTime - Leaves) / (Lands - Leaves);
			const FVector From = Hand(), To = R.Car()->GetActorLocation() + FVector(0, 0, 160);
			Flying->SetWorldLocationAndRotation(FMath::Lerp(From, To, double(Q)) + FVector(0, 0, 500.f * Q * (1.f - Q)), FRotator(Q * 500.f, Q * 300.f, 0).Quaternion());
			Flying->SetVisibility(true, true);
		}
		else if (Flying) Flying->SetVisibility(false, true);

		const ATowerActor* O = Seen.Get();
		float Want = 0.f;
		if (O && !bOut) Want = FMath::Clamp(Side(O->GetActorLocation()), -100.f, 100.f);
		if (ThrowTime >= 0.f && R.Car()) Want = FMath::Clamp(Side(R.Car()->GetActorLocation()), -130.f, 130.f);
		if (LoudTime >= 0.f) Want = 0.f;
		Facing = FMath::FInterpTo(Facing, Want, Dt, 6.f);

		// How far the cone is out. He talks in words, not in one long tone.
		const float Word = FMath::Abs(FMath::Sin(Beat * 17.f)) * (0.55f + 0.45f * FMath::Sin(Beat * 5.3f));
		const float Talk = bOut ? FMath::Max(0.f, 1.f - Sunk) * FMath::Abs(FMath::Sin(Beat * 5.f)) : LoudTime >= NeedleHits ? 0.7f + 0.5f * FMath::Sin(Beat * 60.f) : SayTime >= 0.f || PointTime >= 0.f ? Word : 0.f;
		if (!Waist) { Leaf(); return; }

		const float Point = PointTime < 0.f ? 0.f : FMath::Clamp(FMath::Min(PointTime / 0.15f, (1.3f - PointTime) / 0.3f), 0.f, 1.f);
		const float Throw = ThrowTime < 0.f ? 0.f : ThrowTime < Leaves ? -ThrowTime / Leaves : FMath::Max(0.f, 1.f - (ThrowTime - Leaves) / 0.5f);
		const float Loud = LoudTime < 0.f ? 0.f : LoudTime < NeedleHits ? -0.6f * LoudTime / NeedleHits : FMath::Clamp((Loudest - LoudTime) / 0.4f, 0.f, 1.f);
		const float Breath = FMath::Sin(Beat * 1.9f) * (1.f - Sunk);
		// Forward is a turn about the side of the model, and minus leans him to the front.
		const FQuat Lean = Gaze(Facing, -Sunk * 38.f - FMath::Max(Loud, 0.f) * 8.f + FMath::Max(-Loud, 0.f) * 22.f + Breath * 1.5f);
		Waist->SetRelativeTransform(FTransform(Lean, FVector(0, 0, 250.f - Sunk * 60.f), FVector(Big + FMath::Max(Loud, 0.f) * 0.12f)));
		Neck->SetRelativeTransform(FTransform(Gaze(0.f, -Sunk * 30.f + Breath * 2.f), FVector(0, 0, 760.f)));
		Cone->SetRelativeTransform(FTransform(FRotator(0, 0, 90).Quaternion(), FVector(0, 175.f + Talk * 60.f, 130.f), FVector(2.4f + Talk * 0.3f, 2.4f + Talk * 0.3f, 0.5f)));
		// Arms hang down along -Z. Plus lifts them to the front.
		const float Count = SayTime >= 0.f ? 25.f + 18.f * FMath::Sin(Beat * 7.f) : 0.f;
		ArmR->SetRelativeTransform(FTransform(FQuat(FVector::ForwardVector, FMath::DegreesToRadians(8.f + Point * 85.f + Throw * 110.f + FMath::Max(Loud, 0.f) * 150.f)), FVector(-460.f, 0, 640.f)));
		ArmL->SetRelativeTransform(FTransform(FQuat(FVector::ForwardVector, FMath::DegreesToRadians(8.f + Count + FMath::Max(Loud, 0.f) * 150.f)), FVector(460.f, 0, 640.f)));
		if (Paper && Sheet != Written) { Written = Sheet; Paper->SetText(FText::FromString(SheetFor(Sheet))); if (bStands) { Play("Flip"); Say("MaxFlips", 3.f); } }
	}

private:
	/** Only the open sheet of his flip chart shows. For another one he reaches over and turns it. */
	void Leaf()
	{
		if (DrawnFor(Sheet) != Open && Playing("Flip") < 0.f)
		{
			Play("Flip");
			if (Playing("Flip") < 0.f) Open = DrawnFor(Sheet); // there is no such move
			Say("MaxFlips", 3.f);
		}
		for (int32 i = 0; i < UE_ARRAY_COUNT(Drawn); ++i) if (i != Open) Show(Drawn[i].Value, false);
	}
	/** Quieter or louder than the rest, as the F1 menu says. */
	void Say(FName Sound, float Every) { if (FMax::Voice > 0.f && T.Index != INDEX_NONE && (Every <= 0.f || T.Every(Sound, Every))) R.Noise(Sound, T.GetActorLocation() + FVector(0, 0, 1100), FMax::Voice / 100.f); }
	void LookAt(ATowerActor& O) { Seen = &O; Sheet = O.Info->Name; }
	/** Degrees he has to turn to face a place. */
	float Side(const FVector& At) const
	{
		const FVector D = T.GetActorTransform().InverseTransformPositionNoScale(At);
		return FMath::UnwindDegrees(float(FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X))) - 90.f);
	}
	FVector Hand() const { return T.GetActorLocation() + FVector(0, 0, 900) + (R.Car()->GetActorLocation() - T.GetActorLocation()).GetSafeNormal2D() * 450.; }

	FTape Tape() const { return { T.Stat("TapeDamage"), T.Stat("TapeFireRate"), T.Stat("TapeSeconds"), T.Stat("TapeReach"), &T }; }

	/** Live on Air: every tower on the map hears him. */
	void OnAir(float Seconds) { Everybody(Seconds); Play("OnAir"); R.Noise2D("MaxOnAir"); }

public:
	void Everybody(float Seconds)
	{
		FStage& S = StageOf(R);
		TArray<ATowerActor*> All;
		for (ATowerActor* O : R.AllTowers()) if (!Talks(*O)) { Give(S, R, *O, Tape(), Seconds); All.Add(O); }
		const FVector At = R.Car() ? R.Car()->GetActorLocation() : T.GetActorLocation();
		All.Sort([&At](const ATowerActor& X, const ATowerActor& Y) { return FVector::DistSquared2D(X.GetActorLocation(), At) < FVector::DistSquared2D(Y.GetActorLocation(), At); });
		for (int32 i = 0; i < FMath::Min(All.Num(), 2); ++i) R.Noise("MaxTapePlays", All[i]->GetActorLocation());
	}

	/** One cassette, about 0.6 m wide, or big enough to see it fly. */
	static UStaticMeshComponent* Cassette(AActor& Owner, USceneComponent* On, bool bLarge)
	{
		UStaticMeshComponent* S = Plain(Owner, On, TEXT("Cube"), Orange);
		const float K = bLarge ? 2.f : 1.f;
		S->SetRelativeScale3D(FVector(0.62f * K, 0.4f * K, 0.1f * K));
		for (const float X : { -25.f, 25.f }) { UStaticMeshComponent* Reel = Plain(Owner, S, TEXT("Cylinder"), Dark); Reel->SetRelativeTransform(FTransform(FQuat::Identity, FVector(X, 0, 0), FVector(0.22f, 0.34f, 1.2f))); }
		return S;
	}

private:
	/** Until his model is there: a V of a suit with a loudspeaker for a mouth, out of the engine's plain shapes. */
	void Dress()
	{
		if (!Waist)
		{
			const auto Joint = [this](USceneComponent* On) { USceneComponent* J = NewObject<USceneComponent>(&T); J->SetMobility(EComponentMobility::Movable); J->SetupAttachment(On); J->RegisterComponent(); T.Keep(J); return J; };
			const auto Put = [this](USceneComponent* On, const TCHAR* Shape, const FLinearColor& Color, const FVector& At, const FVector& Size, const FRotator& Turned = FRotator::ZeroRotator)
			{
				UStaticMeshComponent* S = Plain(T, On, Shape, Color);
				S->SetRelativeTransform(FTransform(Turned.Quaternion(), At, Size / 100.));
				T.Keep(S);
				return S;
			};
			USceneComponent* Root = T.GetRootComponent();
			Put(Root, TEXT("Cylinder"), Wood, FVector(0, 0, 30), FVector(780, 780, 60));
			for (const float X : { -110.f, 110.f }) Put(Root, TEXT("Cylinder"), SuitDark, FVector(X, 0, 155), FVector(130, 150, 200));
			Waist = Joint(Root); Neck = Joint(Waist);
			// The engine's cone points up, so he stands on its tip.
			Coat.Add(Put(Waist, TEXT("Cone"), Suit, FVector(0, 0, 340), FVector(1000, 480, 820), FRotator(0, 0, 180)));
			Coat.Add(Put(Waist, TEXT("Sphere"), Suit, FVector(-440, 0, 660), FVector(300, 330, 260)));
			Coat.Add(Put(Waist, TEXT("Sphere"), Suit, FVector(440, 0, 660), FVector(300, 330, 260)));
			Put(Waist, TEXT("Cube"), Towel, FVector(0, 190, 610), FVector(190, 40, 260));
			Put(Waist, TEXT("Cube"), SuitDark, FVector(0, 215, 570), FVector(60, 30, 320));
			Put(Neck, TEXT("Cylinder"), Wood, FVector(0, 0, 200), FVector(420, 360, 420));
			Put(Neck, TEXT("Sphere"), Dark, FVector(0, -20, 430), FVector(470, 420, 220));
			for (const float X : { -95.f, 95.f }) { Put(Neck, TEXT("Sphere"), Towel, FVector(X, 160, 310), FVector(150, 90, 170)); Put(Neck, TEXT("Sphere"), Dark, FVector(X, 200, 305), FVector(60, 40, 75)); }
			Put(Neck, TEXT("Cylinder"), Dark, FVector(0, 172, 130), FVector(290, 290, 30), FRotator(0, 0, 90));
			Cone = Put(Neck, TEXT("Cone"), Gold, FVector(0, 175, 130), FVector(240, 240, 50), FRotator(0, 0, 90));
			ArmR = Joint(Waist); ArmL = Joint(Waist);
			for (USceneComponent* Arm : { ArmR, ArmL }) { Coat.Add(Put(Arm, TEXT("Cylinder"), Suit, FVector(0, 0, -240), FVector(130, 130, 480))); Put(Arm, TEXT("Sphere"), Towel, FVector(0, 0, -520), FVector(190, 190, 190)); }
			// The flip chart beside him.
			Put(Root, TEXT("Cube"), Wood, FVector(-345, 250, 230), FVector(24, 24, 440));
			Put(Root, TEXT("Cube"), Towel, FVector(-345, 270, 420), FVector(330, 14, 380));
			Paper = NewObject<UTextRenderComponent>(&T);
			Paper->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			Paper->SetGenerateOverlapEvents(false);
			Paper->SetCanEverAffectNavigation(false);
			Paper->SetMobility(EComponentMobility::Movable);
			Paper->SetupAttachment(Root);
			Paper->SetHorizontalAlignment(EHTA_Center);
			Paper->SetVerticalAlignment(EVRTA_TextCenter);
			Paper->SetWorldSize(44.f);
			Paper->SetTextRenderColor(FColor(20, 45, 90));
			Paper->SetRelativeLocationAndRotation(FVector(-345, 280, 420), FRotator(0, 90, 0)); // text looks along +X
			Paper->SetText(FText::FromString(SheetFor(NAME_None)));
			Paper->RegisterComponent();
			T.Keep(Paper);
		}
		for (UStaticMeshComponent* S : Coat) Paint(S, A >= 6 ? Gold : Suit);
		// A bit bigger with every tier. The stage and the chart stay.
		Big = 1.f + 0.05f * FMath::Max(A, B);
	}

	bool bStands = false;
	TArray<TWeakObjectPtr<ATowerActor>> Meets;
	TWeakObjectPtr<ATowerActor> Seen;
	FName Sheet = NAME_None, Written = NAME_None;
	int32 Open = 0;
	float SayTime = -1.f, PointTime = -1.f, ThrowTime = -1.f, LoudTime = -1.f, Loudest = 7.f, Beat = 0.f, Sunk = 0.f, Facing = 0.f, Big = 1.f;
	// Kept alive by the tower.
	USceneComponent* Waist = nullptr, *Neck = nullptr, *ArmL = nullptr, *ArmR = nullptr;
	UStaticMeshComponent* Cone = nullptr, *Flying = nullptr;
	UTextRenderComponent* Paper = nullptr;
	TArray<UStaticMeshComponent*> Coat;
};

TSharedPtr<FTowerAct> MakeMax(ATowerActor& Tower) { return MakeShared<FMaxAct>(Tower); }
static FMaxAct* ActOf(const ATowerActor* T) { return T && T->Info->Name == "MaxVolume" ? static_cast<FMaxAct*>(T->Character()) : nullptr; }

// ---------------------------------------------------------------- the rest of the round

namespace
{
	/** Ready to go on somebody's head, made the first time it's needed. */
	void EnsureBandMats(FStage& Stage, ARoundGame& R)
	{
		if (!Stage.ClothMat.IsValid() || !Stage.StripeMat.IsValid())
		{
			if (UMaterialInterface* Atlas = CachedAtlas())
			{
				if (!Stage.ClothMat.IsValid())
				{
					UMaterialInstanceDynamic* Mid = UMaterialInstanceDynamic::Create(Atlas, &R);
					Mid->SetVectorParameterValue("Tint", Towel);
					Mid->SetScalarParameterValue("Rough", 0.95f);
					Stage.ClothMat = Mid;
				}
				if (!Stage.StripeMat.IsValid())
				{
					UMaterialInstanceDynamic* Mid = UMaterialInstanceDynamic::Create(Atlas, &R);
					Mid->SetVectorParameterValue("Tint", Suit);
					Mid->SetScalarParameterValue("Rough", 0.95f);
					Stage.StripeMat = Mid;
				}
			}
		}
	}

	void EnsureBandPools(FStage& Stage, ARoundGame& R)
	{
		EnsureBandMats(Stage, R);
		UInstancedStaticMeshComponent* ClothComp = Stage.BandClothComp.Get();
		if (Stage.BandClothPool.Mesh && (!ClothComp || ClothComp->GetOwner() != &R)) { Stage.BandClothPool = FInstancePool(); Stage.BandClothComp.Reset(); }
		UInstancedStaticMeshComponent* StripeComp = Stage.BandStripeComp.Get();
		if (Stage.BandStripePool.Mesh && (!StripeComp || StripeComp->GetOwner() != &R)) { Stage.BandStripePool = FInstancePool(); Stage.BandStripeComp.Reset(); }
		if (!Stage.BandClothPool.Mesh && R.GetRootComponent())
		{
			if (UStaticMesh* Cyl = CachedShape(TEXT("Cylinder")))
			{
				Stage.BandClothPool.Mesh = FInstancePool::Make(&R, Cyl, 0, false, false, 32, Stage.ClothMat.Get());
				Stage.BandClothComp = Stage.BandClothPool.Mesh;
				Stage.BandClothPool.End();
			}
		}
		if (!Stage.BandStripePool.Mesh && R.GetRootComponent())
		{
			if (UStaticMesh* Cyl = CachedShape(TEXT("Cylinder")))
			{
				Stage.BandStripePool.Mesh = FInstancePool::Make(&R, Cyl, 0, false, false, 32, Stage.StripeMat.Get());
				Stage.BandStripeComp = Stage.BandStripePool.Mesh;
				Stage.BandStripePool.End();
			}
		}
	}

	void MakeBands(FStage& Stage, FListener& L, ATowerActor& T, ARoundGame& R)
	{
		if (L.bMade) return;
		L.bMade = true;
		EnsureBandMats(Stage, R);
		for (const FPlace& P : Places)
		{
			if (P.Tower != T.Info->Name) continue;
			const int32 HeadIdx = T.Pieces.IndexOfByPredicate([&P](const ATowerActor::FPiece& X) { return X.Name == P.Part; });
			if (HeadIdx == INDEX_NONE) continue;
			FBand& B = L.Bands.AddDefaulted_GetRef();
			B.Place = &P; B.HeadIdx = HeadIdx;
			if (!FMax::bInstanceBands)
			{
				UStaticMeshComponent* Cloth = Plain(T, T.GetRootComponent(), TEXT("Cylinder"), Towel, 0.95f, Stage.ClothMat.Get());
				UStaticMeshComponent* Stripe = Plain(T, T.GetRootComponent(), TEXT("Cylinder"), Suit, 0.95f, Stage.StripeMat.Get());
				for (UStaticMeshComponent* S : { Cloth, Stripe })
				{
					S->SetUsingAbsoluteLocation(true); S->SetUsingAbsoluteRotation(true); S->SetUsingAbsoluteScale(true);
					S->SetVisibility(false); T.Keep(S);
				}
				B.Cloth = Cloth; B.Stripe = Stripe;
			}
		}
	}

	void EnsureLegacyBandComps(FStage& Stage, FBand& B, ATowerActor& T, ARoundGame& R)
	{
		if (B.Cloth.IsValid() && B.Stripe.IsValid()) return;
		EnsureBandMats(Stage, R);
		UStaticMeshComponent* Cloth = Plain(T, T.GetRootComponent(), TEXT("Cylinder"), Towel, 0.95f, Stage.ClothMat.Get());
		UStaticMeshComponent* Stripe = Plain(T, T.GetRootComponent(), TEXT("Cylinder"), Suit, 0.95f, Stage.StripeMat.Get());
		for (UStaticMeshComponent* S : { Cloth, Stripe })
		{
			S->SetUsingAbsoluteLocation(true); S->SetUsingAbsoluteRotation(true); S->SetUsingAbsoluteScale(true);
			S->SetVisibility(false); T.Keep(S);
		}
		B.Cloth = Cloth; B.Stripe = Stripe;
	}

	/** Puts the bands on and takes them off, with a bounce when the boost goes up. Ghost is a see-through Max who isn't built yet. */
	void Dress(FStage& S, ARoundGame& R, float Dt, const ATowerActor* Ghost)
	{
		const double Now = R.Crowd()->Clock();
		S.Listeners.RemoveAll([](const FListener& L) { return !L.Who.IsValid(); });
		const bool bInst = FMax::bInstanceBands;
		if (bInst)
		{
			EnsureBandPools(S, R);
			S.BandClothPool.Begin();
			S.BandStripePool.Begin();
		}
		else
		{
			if (S.BandClothPool.Mesh && S.BandClothComp.IsValid() && S.BandClothPool.HasShownInstances()) { S.BandClothPool.Begin(); S.BandClothPool.End(); }
			if (S.BandStripePool.Mesh && S.BandStripeComp.IsValid() && S.BandStripePool.HasShownInstances()) { S.BandStripePool.Begin(); S.BandStripePool.End(); }
		}
		const FViewCull& BandView = FViewCull::Current(R.GetWorld());
		int32 BandsBuilt = 0;
		for (ATowerActor* T : R.AllTowers())
		{
			if (!T || Talks(*T)) continue;
			const FHeard H = Hear(S, *T, Now);
			const bool bTries = Ghost && FVector::Dist2D(Ghost->GetActorLocation(), T->GetActorLocation()) <= FMax::Reach(*Ghost);
			// The heads of two towers that merged are hidden, so there is nothing to wear it on.
			const bool bWant = (FMax::Bands == 2 || (FMax::Bands == 1 && ((H.By > 0.f && !T->IsKnockedOut()) || bTries))) && !MergedTowers::Whole(R, *T);
			if (!bWant && !S.Listeners.ContainsByPredicate([T](const FListener& X) { return X.Who.Get() == T; })) continue;
			FListener& L = ListenerOf(S, *T);
			if (bWant && !L.bMade && (bInst || BandsBuilt < 2)) { MakeBands(S, L, *T, R); ++BandsBuilt; }
			const FVector Over = L.Bands.Num() && L.Bands[0].Cloth.IsValid() ? L.Bands[0].Cloth->GetComponentLocation() : T->GetActorLocation() + FVector(0, 0, 1100);
			if (bWant && !L.bOn && !bTries)
			{
				if (FMax::Bands == 1) R.Noise("MaxBand", Over);
				if (FMaxAct* Coach = ActOf(H.From)) Coach->Meet(*T);
			}
			// Sweat flies when it gets better, and all the time while he is all the way up.
			if (L.bOn && !Ghost && (H.By > L.By + 0.01f || (H.bLoud && L.Hop <= 0.f))) { L.Hop = 1.f; R.Fx()->Burst(Over, 5, 0.7f, Towel, Suit, 0.1f); }
			L.bOn = bWant; L.By = H.By;
			L.Grow = FMath::FInterpConstantTo(L.Grow, bWant ? 1.f : 0.f, Dt, 4.f);
			L.Hop = FMath::Max(L.Hop - Dt * 2.2f, 0.f);
			// Stretches over the head and snaps back.
			const float Wide = (1.f + 0.35f * FMath::Sin(L.Grow * PI) + 0.08f * FMath::Sin(L.Hop * PI * 3.f)) * FMax::BandWide / 100.f, Up = 0.4f * FMath::Abs(FMath::Sin(L.Hop * PI * 2.f));
			for (FBand& B : L.Bands)
			{
				if (!B.Place || B.HeadIdx == INDEX_NONE) continue;
				const bool bSeen = L.Grow > 0.05f && T->IsPieceVisible(B.HeadIdx);
				if (bInst)
				{
					if (B.Cloth.IsValid() && B.Cloth->GetVisibleFlag()) B.Cloth->SetVisibility(false);
					if (B.Stripe.IsValid() && B.Stripe->GetVisibleFlag()) B.Stripe->SetVisibility(false);
					if (!bSeen) continue;
					const FTransform HeadWorld = T->PieceWorldTransform(B.HeadIdx);
					const float HighOffset = Up + (FMax::BandHigh - 100.f) / 50.f;
					const FPlace& P = *B.Place;
					const FQuat Tip(FVector::ForwardVector, FMath::DegreesToRadians(P.Tip));
					const FVector At = FVector(P.At.X, -P.At.Y, P.At.Z) * 100. + Tip.RotateVector(FVector(0, 0, HighOffset * 100.f));
					const FTransform ClothTf = FTransform(Tip, At, FVector(P.Size.X * 2.08 * Wide, P.Size.Y * 2.08 * Wide, P.Size.Z * 2.)) * HeadWorld;
					if (!BandView.InFrustum(ClothTf.GetLocation(), 350.f)) continue;
					const FTransform StripeTf = FTransform(Tip, At, FVector(P.Size.X * 2.11 * Wide, P.Size.Y * 2.11 * Wide, P.Size.Z * 0.6)) * HeadWorld;
					S.BandClothPool.Add(ClothTf);
					S.BandStripePool.Add(StripeTf);
					continue;
				}
				EnsureLegacyBandComps(S, B, *T, R);
				if (!B.Cloth.IsValid() || !B.Stripe.IsValid()) continue;
				if (bSeen != B.Cloth->GetVisibleFlag()) { B.Cloth->SetVisibility(bSeen); B.Stripe->SetVisibility(bSeen); if (bSeen) B.LastWide = -1.f; }
				if (!bSeen) continue;
				const FTransform HeadWorld = T->PieceWorldTransform(B.HeadIdx);
				const float HighOffset = Up + (FMax::BandHigh - 100.f) / 50.f;
				if (FMath::Abs(Wide - B.LastWide) < 0.0005f && FMath::Abs(HighOffset - B.LastUp) < 0.0005f && HeadWorld.Equals(B.LastHeadTf, 0.01)) continue;
				B.LastWide = Wide; B.LastUp = HighOffset; B.LastHeadTf = HeadWorld;
				const FPlace& P = *B.Place;
				const FQuat Tip(FVector::ForwardVector, FMath::DegreesToRadians(P.Tip));
				// Art has the front at -Y. Slid along the way the band faces, so the one around the barrel moves along it.
				const FVector At = FVector(P.At.X, -P.At.Y, P.At.Z) * 100. + Tip.RotateVector(FVector(0, 0, HighOffset * 100.f));
				// The engine's cylinder is 1 m wide and high. The band sits a little outside of the head, and the stripe a little outside of that.
				B.Cloth->SetWorldTransform(FTransform(Tip, At, FVector(P.Size.X * 2.08 * Wide, P.Size.Y * 2.08 * Wide, P.Size.Z * 2.)) * HeadWorld);
				B.Stripe->SetWorldTransform(FTransform(Tip, At, FVector(P.Size.X * 2.11 * Wide, P.Size.Y * 2.11 * Wide, P.Size.Z * 0.6)) * HeadWorld);
			}
		}
		if (bInst)
		{
			S.BandClothPool.End();
			S.BandStripePool.End();
		}
	}

	/** The tapes on your roof, one on top of the other. */
	void Load(FStage& S, ABuggyPawn* Car, int32 Count)
	{
		S.OnRoof.RemoveAll([](const TWeakObjectPtr<UStaticMeshComponent>& X) { return !X.IsValid(); });
		if (Car) while (S.OnRoof.Num() < Count) S.OnRoof.Add(FMaxAct::Cassette(*Car, Car->GetRootComponent(), false));
		for (int32 i = 0; i < S.OnRoof.Num(); ++i)
		{
			UStaticMeshComponent* X = S.OnRoof[i].Get();
			if (X->GetVisibleFlag() != (i < Count)) X->SetVisibility(i < Count, true);
			if (!Car || i >= Count) continue;
			const float Size = Car->GetSize();
			X->SetRelativeTransform(FTransform(FRotator(0, 90 + i * 12, 0), (Car->Model().Roof + FVector(-35, 0, Car->Model().RoofSize.X + 8 + i * 11)) * Size, FVector(0.62, 0.4, 0.1) * Size));
		}
	}

	/** A new round: nothing of the old one is left, but the tapes on the roof can be used again. */
	void StartOver(FStage& S, const ARoundGame& R)
	{
		Load(S, R.Car(), 0);
		if (UInstancedStaticMeshComponent* Old = S.BandClothComp.Get()) Old->DestroyComponent();
		if (UInstancedStaticMeshComponent* Old = S.BandStripeComp.Get()) Old->DestroyComponent();
		TArray<TWeakObjectPtr<UStaticMeshComponent>> Roof = MoveTemp(S.OnRoof);
		S = FStage(); S.Round = &R; S.Serial = R.Serial; S.OnRoof = MoveTemp(Roof);
	}

	void Lines(const ARoundGame& R, const ATowerActor& M)
	{
		const FVector From = M.GetActorLocation() + FVector(0, 0, 900);
		for (const ATowerActor* T : R.AllTowers()) if (T && !Talks(*T) && FVector::Dist2D(T->GetActorLocation(), M.GetActorLocation()) <= FMax::Reach(M)) R.Fx()->Beam(From, T->GetActorLocation() + FVector(0, 0, 900), 34.f, Suit, 0.6f);
	}

	/** Towers he would reach from there. */
	TArray<const ATowerActor*> InReach(const ARoundGame& R, const FVector& Where, float Metres)
	{
		TArray<const ATowerActor*> Out;
		for (const ATowerActor* T : R.AllTowers()) if (T && !Talks(*T) && FVector::Dist2D(T->GetActorLocation(), Where) <= Metres * FMax::Far * TowerSquares::FartherAt(R.Map(), Where)) Out.Add(T); // percent of metres are cm
		return Out;
	}
}

float FMax::Reach(const ATowerActor& Tower)
{
	const float R = Tower.Stat(PepRadiusName);
	return R > 0.f ? R * Far * TowerSquares::Farther(Tower) : Tower.Range();
}

static bool Squares(const FStage& S)
{
	const auto Any = [](const ATowerActor* M) { return M && M->Squares; };
	return S.Talkers.ContainsByPredicate([&](const FTalker& K) { return Any(K.Who.Get()); }) || S.Listeners.ContainsByPredicate([&](const FListener& L) { return Any(L.Tape.From.Get()); });
}

float FMax::Boost(const ARoundGame& Round, const FDamageFrom& From, const FSurfer* To)
{
	const FStage& S = StageOf(Round);
	const double Now = Round.Crowd()->Clock();
	if (From.IsCar()) return Now < S.CarUntil && From.Weapon != RamName && From.Weapon != TrickName ? 1.f + S.CarBy : 1.f;
	if (S.Talkers.IsEmpty() && S.Listeners.IsEmpty()) return 1.f;
	const ATowerActor* T = Round.Tower(From.Tower);
	if (!T) return 1.f;
	// On a square for crowds, strong ones or flyers he helps more against those. Every cheer counts with its own square before the best one is chosen.
	return 1.f + Hear(S, *T, Now, &Round, Squares(S) ? To : nullptr).By;
}

void FMax::Paid(const ARoundGame& Round, const FDamageFrom& From, float Share, float Real, const FSurfer* To)
{
	FStage& S = StageOf(Round);
	const ATowerActor* T = From.IsCar() ? nullptr : Round.Tower(From.Tower);
	if (!T) return;
	S.Done += Real;
	if (S.Talkers.IsEmpty() && S.Listeners.IsEmpty()) return;
	const FHeard H = Hear(S, *T, Round.Crowd()->Clock(), &Round, Squares(S) ? To : nullptr);
	if (H.By <= 0.f) return;
	S.Gained += Real * H.By / (1.f + H.By);
	if (H.From) H.From->Feed(Share * Round.Rule(AssistShareName));
}

void FMax::Link(ARoundGame& Round)
{
	FStage& S = StageOf(Round);
	++S.Rev;
	const double Now = Round.Crowd()->Clock();
	S.Talkers.RemoveAll([&Round](const FTalker& K) { return !K.Who.IsValid() || !Round.AllTowers().Contains(K.Who.Get()); });
	for (ATowerActor* T : Round.AllTowers())
	{
		if (!T) continue;
		if (Talks(*T) && !S.Talkers.ContainsByPredicate([T](const FTalker& K) { return K.Who.Get() == T; })) { FTalker K; K.Who = T; S.Talkers.Add(K); }
		if (const FListener* L = Listening(S, *T, Now)) T->Rate = FMath::Max(T->Rate, 1.f + L->Tape.Rate);
	}
}

void FMax::Advance(ARoundGame& Round, float Dt)
{
	FStage& S = StageOf(Round);
	ABuggyPawn* Car = Round.Car();
	const double Now = Round.Crowd()->Clock();
	if (Round.AllTowers().IsEmpty())
	{
		StartOver(S, Round);
		return;
	}
	// Nobody can answer these without him.
	if (S.Talkers.IsEmpty()) bThrow = bLoud = bEverybody = bTurn = false;

	bool bLink = S.bRelink;
	S.bRelink = false;
	for (FListener& L : S.Listeners) if (L.Until > 0 && Now >= L.Until) { L.Until = 0; ++S.Rev; bLink = true; }

	// ---- the next tower you pass that needs a tape
	const bool bLanded = S.LandsAt > 0 && Now >= S.LandsAt;
	if (bLanded) { S.LandsAt = 0; Round.Noise2D("MaxTapeLands"); if (Car && Now < S.CarUntil) Round.Fx()->Confetti(Car->GetActorLocation() + FVector(0, 0, 150), 14); }
	if (S.Tapes > 0 && S.LandsAt <= 0 && Car && Round.GetPhase() == ERoundPhase::Fighting && Round.Crowd()->Alive() > 0)
		for (ATowerActor* T : Round.AllTowers())
		{
			if (S.Tapes <= 0) break;
			if (!T || T->IsKnockedOut() || Talks(*T) || FVector::Dist2D(T->GetActorLocation(), Car->GetActorLocation()) > S.Cargo.Close * Pass) continue;
			if (Listening(S, *T, Now) || Hear(S, *T, Now).bNear) continue;
			Give(S, Round, *T, S.Cargo, S.Cargo.Seconds);
			Round.Noise("MaxTapePlays", T->GetActorLocation());
			--S.Tapes; bLink = true; S.bRelink = false;
		}
	if (bLink) Round.LinkTowers();

	Load(S, Car, S.LandsAt > 0 ? 0 : S.Tapes);
	Dress(S, Round, Dt, nullptr);
	if (bLines) for (const FTalker& K : S.Talkers) if (const ATowerActor* M = K.Who.Get(); M && !M->IsKnockedOut()) Lines(Round, *M);
}

void FMax::Preview(ARoundGame& Round, const ATowerActor* Ghost, const ATowerActor* Chosen, float Dt)
{
	if (Ghost && !Talks(*Ghost)) Ghost = nullptr;
	if (const ATowerActor* M = Ghost ? Ghost : Chosen && Talks(*Chosen) ? Chosen : nullptr) Lines(Round, *M);
	Dress(StageOf(Round), Round, Dt, Ghost);
}

FString FMax::Promise(const ARoundGame& Round, const FVector& Where, FName Type)
{
	if (Type != "MaxVolume") return FString(); // asked in every frame, for every kind
	const TMap<FName, float> Stats = FGameData::Get().TowerStats(Type, 0, 0);
	const float Metres = Stats.FindRef("PepRadius");
	const FTowerInfo* I = FGameData::Get().Tower(Type);
	if (Metres <= 0.f || !I) return FString();
	const int32 N = InReach(Round, Where, Metres).Num();
	return N ? FString::Printf(TEXT("%s: +%d%% for %d %s"), *I->DisplayName, FMath::RoundToInt(Stats.FindRef("PepDamage") * Near), N, N == 1 ? TEXT("tower") : TEXT("towers")) : FString::Printf(TEXT("%s reaches no tower from here"), *I->DisplayName);
}

float FMax::Worth(const ARoundGame& Round, const FVector& Where, FName Type)
{
	const FStage& S = StageOf(Round);
	float V = 0.f;
	for (const ATowerActor* T : InReach(Round, Where, FGameData::Get().TowerStats(Type, 0, 0).FindRef("PepRadius"))) if (!Hear(S, *T, Round.Crowd()->Clock()).bNear) V += (60.f + T->Earned) / 100.f;
	return V;
}

void FMax::Motivate(ARoundGame& Round, const ATowerActor& Max, float Seconds) { if (FMaxAct* Act = ActOf(&Max)) Act->Everybody(Seconds); }
float FMax::Share() { return StageNow.Done > 0 ? float(StageNow.Gained / StageNow.Done) : 0.f; }
int32 FMax::Handed() { return StageNow.Handed; }
