#include "FxField.h"
#include "RoundGame.h"
#include "WeaponMapShow.h"
#include "WeaponMerge.h"

/**
 * Dance floor: disco ball and loud speakers. The bass drops: a giant, bored fish falls out of the sky onto a record, and everybody around the car copies his moves.
 * Round effect, the Drop: the music builds up, and then every tower and every weapon goes off at once.
 */
class FDanceFloorAct : public FMergeAct
{
	struct FTile { FVector At = FVector::ZeroVector; FQuat Turn = FQuat::Identity; float Away = 0; int32 Color = 1; };
	/** One fish. T is the time in Bass_Drop, and the armadillo dances with the same clock. */
	struct FBass { FShot W; FVector At = FVector::ZeroVector, StarFrom = FVector::ZeroVector; FQuat Turn = FQuat::Identity; float T = 0, Size = 1; bool bBig = false, bHit = false, bFresh = false; TArray<FTile> Tiles; FPropMemo Memo; };
	TArray<FBass> Fish;
	FPropMemo Star, Beams;
	FVector StarAt = FVector::ZeroVector;
	float StarSize = 1;
	double StarGone = -100;
	/** The build-up of the Drop, below 0 while there is none. */
	double Build = -1, NextDrop = -1;
	bool bCast = false;
	FVector Where = FVector::ZeroVector;

	/** Bass_Drop hits on frame 16 and lasts 91. The armadillo hangs 11.5 m above, along the fish's own up. */
	static constexpr float Hits = 0.5f, Lasts = 90.f / 30.f, High = 1150.f, MadeFor = 1700.f, Record = 655.f, StarMoves = 13.f / 30.f, Goes = 20.f / 30.f;
	static constexpr float TileApart = 275.f, TilesTo = 1450.f, LightSpeed = 2800.f, Beat = 0.75f, BigSize = 1.6f, FirstDrop = 9.f;
	static constexpr int32 MostTiles = 30, MostShafts = 14;

public:
	virtual TArray<FName> Pieces() const override
	{
		return { "MegaBass", "DiscoStar", "DiscoStar_Beams", "DanceTile_1", "DanceTile_2", "DanceTile_3", "DanceTile_4", "DanceTile_5", "DanceShaft_1", "DanceShaft_2", "DanceShaft_3", "DanceShaft_4", "DanceShaft_5" };
	}
	virtual FPartClips Part() const override { return { TEXT("DJBooth_Groove"), TEXT("DJBooth_Drop"), 1.f }; }
	virtual void Clear() override { FMergeAct::Clear(); Fish.Reset(); StarGone = -100; Build = NextDrop = -1; bCast = false; FTheDrop::Clear(); }

	virtual bool Fire(const FShot& W) override
	{
		// The Drop has the floor for itself, from its build-up until the big fish is gone.
		if (Build >= 0.0 || Fish.ContainsByPredicate([](const FBass& B) { return B.bBig; }) || (!Always() && Near(CarFlat(), W.Reach, W).IsEmpty())) return false;
		Cast(W, Best(W, W.Reach), false);
		return true;
	}

	virtual void Move(float Dt) override
	{
		TheDrop();
		for (int32 k = 0; k < Fish.Num(); ++k)
		{
			FBass& B = Fish[k];
			B.T += Dt;
			if (B.bHit || B.T < Hits) continue;
			B.bHit = true;
			Hit(k);
			if (!Fish.IsValidIndex(k)) return;
		}
		if (Fish.Num()) Hum("dance_loop", Fish.Last().At);
		if (Fish.RemoveAll([](const FBass& B) { return B.T >= Lasts; }) && Fish.IsEmpty() && Build < 0.0) StarGone = Now();
	}

	virtual void Draw() override
	{
		int32 Tiles = 0, Shafts = 0;
		const FVector Eye = Car() ? Car()->CameraPlace().GetLocation() : CarAt();
		for (int32 k = 0; k < Fish.Num(); ++k)
		{
			FBass& B = Fish[k];
			Put("MegaBass", FTransform(B.Turn, B.At, FVector(B.Size)), "Bass_Drop", B.T, &B.Memo);
			const bool bLast = k == Fish.Num() - 1;
			if (!bLast) continue; // one floor at a time is enough
			const float Grow = Eased((B.T - Hits + 0.1f) * 6.f) * Eased((Lasts - B.T) * 4.f);
			for (const FTile& L : B.Tiles)
			{
				if (Grow <= 0.f || ++Tiles > MostTiles) break;
				Put(Named(TEXT("DanceTile"), L.Color), FTransform(L.Turn, L.At, FVector(Grow)));
				// The wave of light runs outwards on every second beat.
				if (Shafts >= MostShafts || FVector::Dist(L.At, Eye) < 1300.) continue;
				const float Ring = FMath::Fmod(FMath::Max(B.T - Hits, 0.f), Beat) * LightSpeed + Record * B.Size, Up = 1.f - FMath::Abs(Ring - L.Away) / 350.f;
				if (B.T < Hits || Up <= 0.05f) continue;
				++Shafts;
				Put(Named(TEXT("DanceShaft"), L.Color), FTransform(L.Turn, L.At + Skyward(6), FVector(1.f, 1.f, 1.8f * Up)));
			}
			// He slides over to the next fish while that one falls.
			const FVector Above = B.At + B.Turn.RotateVector(FVector::UpVector) * (High * B.Size);
			const float U = Eased(B.T / StarMoves);
			StarAt = B.bBig ? Above : FMath::Lerp(B.StarFrom, Above, double(U)); StarSize = B.Size;
			ShowStar(B.Turn, "Star_Party", B.T, B.bFresh ? FMath::Clamp(B.T * 5.f, 0.f, 1.f) : 1.f);
		}
		if (Build >= 0.0 && !bCast)
		{
			// He flies up over the spot, faster and faster, until his light is one bright column.
			const float Long = FMath::Max(BuildSeconds() - Hits, 0.5f), T = float(Now() - Build);
			const FVector Above = Where + Skyward(High * BigOne());
			StarAt = FMath::Lerp(StarAt, Above, double(FMath::Min(Eased(T / 0.8f), 1.f))); StarSize = FMath::Lerp(StarSize, BigOne(), Eased(T));
			if (Fish.IsEmpty()) ShowStar(FPropArt::Facing(YawAlong(Eye - Where)), "Star_BuildUp", T / Long * ClipSeconds("DiscoStar", "Star_BuildUp"), FMath::Clamp(T * 5.f, 0.f, 1.f));
		}
		if (const float Ago = float(Now() - StarGone); Fish.IsEmpty() && Build < 0.0 && Ago < Goes) ShowStar(FPropArt::Facing(YawAlong(Eye - StarAt)), "Star_Vanish", Ago, 1.f);
		DrawMapLights(Eye, Shafts);
	}

private:
	static FName Named(const TCHAR* Piece, int32 Color) { return FName(*FString::Printf(TEXT("%s_%d"), Piece, Color)); }
	float BuildSeconds() const { return FMath::Max(Effect(TEXT("BuildUpSeconds")), 1.f); }
	float BigOne() const { const FShot W = Shot(); return W.Reach / MadeFor * W.Look * BigSize; }

	void ShowStar(const FQuat& Turn, FName Clip, float Time, float Fade)
	{
		const FTransform At(Turn, StarAt, FVector(StarSize));
		Put("DiscoStar", At, Clip, Time, &Star, Fade);
		Put("DiscoStar_Beams", At, Clip, Time, &Beams, Fade);
	}

	/** In the middle of the thickest crowd in reach, or in front of the car if there is nobody. */
	FVector Best(const FShot& W, float Reach) const
	{
		if (const FSurfer* S = Choose(Near(CarFlat(), Reach, W), 14, [&](const FSurfer& O) { return float(Around(O.Flat(), W.Reach * 0.4f)); })) return Lead(*S, Hits);
		const FVector P = CarAt() + Ahead() * (W.Reach * 0.6f);
		return OnFloor(FVector2f(P.X, P.Y), CarAt().Z);
	}

	void Cast(const FShot& W, const FVector& At, bool bBig)
	{
		FBass B;
		B.W = W; B.At = At; B.bBig = bBig;
		B.Size = W.Reach / MadeFor * W.Look * (bBig ? BigSize : 1.f);
		const float Yaw = Car() ? YawAlong(Car()->CameraPlace().GetLocation() - At) : 0.f;
		// With the ground, but by 10 degrees at most: he stands on his lips and doesn't lean.
		const FVector Up = OnSlope(At, Yaw).RotateVector(FVector::UpVector);
		const float Lean = FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(float(Up.Z), -1.f, 1.f)));
		const FVector Mild = Lean > 10.f ? FMath::Lerp(FVector::UpVector, Up, double(10.f / Lean)).GetSafeNormal() : Up;
		B.Turn = FQuat::FindBetweenNormals(FVector::UpVector, Mild) * FPropArt::Facing(Yaw);
		B.bFresh = Fish.IsEmpty() && !bBig;
		B.StarFrom = B.bFresh ? At + Skyward(High * B.Size * 1.5f) : StarAt;
		Floors(B);
		if (Fish.Num() > 2) Fish.RemoveAt(0);
		Fish.Add(MoveTemp(B));
		Say("dance_drop", At);
	}

	/** Light-up tiles like a chessboard around the record. */
	void Floors(FBass& B) const
	{
		const int32 N = FMath::FloorToInt(TilesTo * 1.2f / TileApart);
		for (int32 x = -N; x <= N; ++x)
			for (int32 y = -N; y <= N; ++y)
			{
				if ((x + y) & 1) continue;
				const float Away = FMath::Sqrt(float(x * x + y * y)) * TileApart;
				if (Away < Record * B.Size + 170.f) continue;
				FTile L;
				const FVector P = B.At + FVector(x * TileApart, y * TileApart, 0);
				L.At = OnFloor(FVector2f(P.X, P.Y), B.At.Z);
				if (FMath::Abs(L.At.Z - B.At.Z) > 350.) continue; // on a wall or down in the gorge
				L.Turn = OnSlope(L.At, 0.f); L.At += Skyward(5); L.Away = Away; L.Color = 1 + (FMath::Abs(x * 3 + y * 7) % 5);
				B.Tiles.Add(L);
			}
		B.Tiles.Sort([](const FTile& A, const FTile& C) { return A.Away < C.Away; });
		if (B.Tiles.Num() > MostTiles) B.Tiles.SetNum(MostTiles);
	}

	void Hit(int32 k)
	{
		// Copies, because a hit can end the round and clear the list.
		const FShot W = Fish[k].W;
		const FVector At = Fish[k].At;
		const bool bBig = Fish[k].bBig;
		static const ESurferClip Moves[3] = { ESurferClip::DanceTwist, ESurferClip::DanceSwim, ESurferClip::DancePoint };
		Fx().Ring(CarAt(), W.Reach, Pinky, 0.5f);
		Fx().Burst(At + Skyward(50), bBig ? 26 : 12, bBig ? 1.8f : 1.1f, Pinky, Sun, 1.5f);
		Shake(At, bBig ? 0.8f : 0.4f);
		if (bBig)
		{
			// Now everything fires, see FTheDrop.
			Say("drop_drops", CarAt());
			FTheDrop::At = Now(); FTheDrop::bNow = true;
			Fx().Confetti(At + Skyward(400), 40);
		}
		for (FSurfer* S : Near(CarAt(), W.Reach, W))
		{
			const int32 Id = S->Id;
			FBlow Blow; Blow.End = ESurferClip::Loud;
			Blow.Kick = Skyward(Dice().FRandRange(850.f, 1250.f)) + (S->Pos - At).GetSafeNormal2D() * Dice().FRandRange(200.f, 500.f);
			Strike(*S, W.Damage, W, Blow);
			if (!Fish.IsValidIndex(k)) return;
			// Whoever is left copies the fish as long as they can't get away.
			if (FSurfer* V = Who(Id); V && Now() < V->StopUntil && !V->Info->bBoss) V->StopClip = Moves[Id % 3];
		}
	}

	// ---- the round effect: the Drop

	/** No Drop after all. The big fish may already be falling for it, half a second early. He goes too, or he still lets everything fire. */
	void CallOff()
	{
		Build = -1.0; bCast = false; NextDrop = -1.0;
		if (Fish.RemoveAll([](const FBass& B) { return B.bBig && !B.bHit; }) && Fish.IsEmpty()) StarGone = Now();
	}

	void TheDrop()
	{
		const double T = Now();
		const bool bAsked = AskedFor();
		if (Build >= 0.0)
		{
			const float Age = float(T - Build);
			if (Round().IsOver() || !EffectOn()) { CallOff(); return; }
			// The fish needs half a second to fall, so he starts before the music is done.
			if (!bCast && Age >= BuildSeconds() - Hits) { bCast = true; Fish.Reset(); Cast(Shot(), Where, true); }
			if (Age >= BuildSeconds()) { Build = -1.0; bCast = false; }
			return;
		}
		if (!EffectOn()) { CallOff(); return; }
		if (NextDrop < 0.0) NextDrop = T + FirstDrop;
		if (!bAsked && (T < NextDrop || !Fighting())) return;
		Build = T; bCast = false;
		NextDrop = T + FMath::Max(Effect(TEXT("Every")), BuildSeconds() + 1.f);
		const FShot W = Shot();
		Where = Best(W, W.Reach * 2.f);
		if (Fish.IsEmpty()) { StarAt = Where + Skyward(300); StarSize = W.Look * 0.5f; }
		Say("drop_build_up", CarAt());
	}

	/** After the Drop, the light runs on over the whole map. */
	void DrawMapLights(const FVector& Eye, int32 Shafts)
	{
		const float Ago = float(Now() - FTheDrop::At);
		if (Ago < 0.f || Ago > 2.2f) return;
		const FVector C = Where;
		const float Out = TilesTo + Ago * LightSpeed;
		for (int32 i = 0; i < 24 && Shafts < 24; ++i)
		{
			const FVector P = C + Toward(i * 15.f + 40.f * FMath::FloorToFloat(Ago * 4.f)) * Out;
			const FVector At = OnFloor(FVector2f(P.X, P.Y), C.Z);
			if (FVector::Dist(At, Eye) < 1300.) continue;
			++Shafts;
			Put(Named(TEXT("DanceShaft"), 1 + i % 5), FTransform(OnSlope(At, i * 15.f), At, FVector(1.3f, 1.3f, 2.6f * (1.f - Ago / 2.2f))));
		}
	}
};

static TWeaponAct<FDanceFloorAct> DanceFloor(TEXT("DanceFloor"), TEXT("Fish"));
static FMergeEffect Drop(TEXT("DanceFloor"), TEXT("the Drop, everything fires at once"));
