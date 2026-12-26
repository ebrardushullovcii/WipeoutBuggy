#include "TankHats.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "EngineUtils.h"
#include "FxField.h"
#include "MapActors.h"
#include "Misc/App.h"
#include "RoundGame.h"
#include "SafeFile.h"
#include "Surprises.h"
#include "TankActor.h"
#include "WhistlerAct.h"

namespace HatBox
{
	/** What belongs to the player. It has a file of its own, so neither the profile nor a saved round has to know about hats. */
	struct FStore
	{
		FSafeFile File{ TEXT("Hats"), FSafeFile::IsTest() };
		TArray<FName> Owned;
		FName Worn;
		bool bUnsaved = false, bCopied = false;
		double Tried = 0.;

		FStore()
		{
			FSafeFile::EFound Found;
			const TSharedRef<FJsonObject> O = File.Load(Found);
			const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
			FString S;
			if (O->TryGetArrayField(TEXT("owned"), List)) for (const TSharedPtr<FJsonValue>& V : *List) if (V && V->TryGetString(S) && !S.IsEmpty() && S.Len() < NAME_SIZE) Owned.AddUnique(FName(*S));
			if (O->TryGetStringField(TEXT("worn"), S) && S.Len() < NAME_SIZE && Owned.Contains(FName(*S))) Worn = FName(*S);
		}
		void Save()
		{
			const TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
			O->SetNumberField(TEXT("version"), 1);
			TArray<TSharedPtr<FJsonValue>> List;
			for (const FName N : Owned) List.Add(MakeShared<FJsonValueString>(N.ToString()));
			O->SetArrayField(TEXT("owned"), List);
			O->SetStringField(TEXT("worn"), Worn.IsNone() ? FString() : Worn.ToString());
			bUnsaved = !File.Save(O);
			Tried = FApp::GetCurrentTime();
		}
	};
	static FStore& Get() { static FStore Box; return Box; }

	static TArray<FHatInfo> Kinds;
	static void Read()
	{
		Kinds.Reset();
		for (const FDataRow& R : FGameData::Get().Table("tank_hats").Rows)
		{
			FHatInfo H;
			H.Name = R.Name("Name"); H.Map = R.Name("Map"); H.Goal = R.Name("Goal"); H.Foe = R.Name("Foe");
			H.DisplayName = R.Text("DisplayName"); H.What = R.Text("What"); H.Icon = R.Text("Icon");
			H.Amount = R.Int("Amount"); H.bReady = R.Flag("Ready");
			H.Piece = FName(*(TEXT("Hat_") + H.Name.ToString()));
			Kinds.Add(H);
		}
	}

	/** From art/tank-hats/places.json, turned into the game's axes: cm, and Y the other way. */
	static const FTransform Up(FQuat(-0.03325, 0.22248, -0.22746, 0.94745), FVector(1314.98, -115.05, 2605.));
	static const FTransform Down(FQuat(-0.44797, 0.18924, -0.10897, 0.86697), FVector(537.26, 1265.69, 2160.));
	static const FTransform Floor(FQuat(-0.05425, 0.02186, -0.05958, 0.99651), FVector(2915.64, 2277.95, 15.));
	/** Over the eye it turns with the face, but only this far, or it would hit the pipes. */
	static constexpr float LeastTurn = -25.f, MostTurn = 75.f;
	/** The short list of waves for trying things out has five, and that is no win worth a hat. */
	static constexpr int32 RealRound = 10;
}

// ---------------------------------------------------------------- the collection

const TArray<FHatInfo>& FTankHats::All()
{
	if (HatBox::Kinds.IsEmpty()) HatBox::Read();
	return HatBox::Kinds;
}

bool FTankHats::Owns(FName Hat) { return HatBox::Get().Owned.Contains(Hat); }
int32 FTankHats::Owned() { int32 N = 0; for (const FHatInfo& H : All()) N += Owns(H.Name); return N; }
FName FTankHats::Worn() { return HatBox::Get().Worn; }

void FTankHats::Wear(FName Hat)
{
	HatBox::FStore& Box = HatBox::Get();
	if (Box.Worn == Hat || (!Hat.IsNone() && !Box.Owned.Contains(Hat))) return;
	Box.Worn = Hat;
	Box.Save();
}

void FTankHats::SetOwned(FName Hat, bool bHas)
{
	HatBox::FStore& Box = HatBox::Get();
	if (Box.Owned.Contains(Hat) == bHas) return;
	if (bHas) Box.Owned.Add(Hat); else Box.Owned.Remove(Hat);
	if (!bHas && Box.Worn == Hat) Box.Worn = NAME_None;
	Box.Save();
}

void FTankHats::ForgetAll()
{
	HatBox::FStore& Box = HatBox::Get();
	Fresh.Reset();
	if (Box.Owned.IsEmpty()) return;
	Box.File.SetAside(TEXT("before-fresh-start"));
	Box.Owned.Reset(); Box.Worn = NAME_None;
	Box.Save();
}

void FTankHats::KeepCopy()
{
	HatBox::FStore& Box = HatBox::Get();
	if (!Box.bCopied) { Box.bCopied = true; Box.File.SetAside(TEXT("before-f1")); }
}

TArray<FString> FTankHats::NewLines()
{
	TArray<FString> Out;
	for (const FName N : Fresh) if (const FHatInfo* H = Find(N)) Out.Add(FString::Printf(TEXT("New hat for the tank: %s"), *H->DisplayName));
	return Out;
}

FName FTankHats::Shown()
{
	// -TankHat=CaptainCap tries that hat on from the start, for pictures. Like the F1 line, it is not saved.
	static const bool bAskedOnTheLine = []
	{
		FString Asked;
		if (FParse::Value(FCommandLine::Get(), TEXT("TankHat="), Asked))
			for (int32 i = 0; i < All().Num(); ++i) if (All()[i].Name == FName(*Asked)) TryOn = i + 2;
		return true;
	}();
	(void)bAskedOnTheLine;
	if (TryOn == 1) return NAME_None;
	return TryOn > 1 && All().IsValidIndex(TryOn - 2) ? All()[TryOn - 2].Name : Worn();
}

// ---------------------------------------------------------------- winning them

void FTankHats::Reset()
{
	// The models stay from round to round, or each one would leave its pools behind.
	TMap<FName, TSharedPtr<FPropArt>> Kept = MoveTemp(OwnArt);
	*this = FTankHats();
	OwnArt = MoveTemp(Kept);
	Fresh.Reset(); More.Reset(); Bumped = Queued = Cheese = 0;
	RescuesWas = FWhistler::Rescues;
	HatBox::Read(); // so an edited table counts from the next round on
}

void FTankHats::Advance(ARoundGame& Game)
{
	HatBox::FStore& Box = HatBox::Get();
	if (Box.bUnsaved && FApp::GetCurrentTime() - Box.Tried > 10.) Box.Save(); // the disk was full, or something else held the file
	if (Game.bQuiet || (!Game.HasSetup() && !bAlways) || Game.FromMoment()) return;
	bRescued |= FWhistler::Rescues != RescuesWas;
	if (const FSurfer* B = Game.Crowd()->Boss()) Met.Add(B->Info->Name);
	WatchPlughole(Game);
	for (const FHatInfo& H : All())
	{
		if (!H.bReady || H.Map != Game.MapName()) continue;
		if (H.Goal == "CleanTank" && Game.Wave() < H.Amount && Game.News.TankLost > 0.f) bEarlyHit = true;
		if (!Owns(H.Name) && IsDone(Game, H)) { Win(Game, H); return; }
	}
}

int32 FTankHats::Count(const ARoundGame& Game, const FHatInfo& H) const
{
	if (H.Goal == "Flips") return Game.News.TricksLanded;
	if (H.Goal == "Tumbleweeds") return Bumped;
	if (H.Goal == "Plughole") return Spat;
	if (H.Goal == "Queue") return Queued;
	if (H.Goal == "CheesePoints") return Cheese;
	if (H.Goal == "CactusHug") return Game.Arms()->Load.EffectLevel("CactusHug");
	return More.FindRef(H.Goal);
}

bool FTankHats::IsDone(const ARoundGame& Game, const FHatInfo& H) const
{
	const bool bWon = Game.GetPhase() == ERoundPhase::Won;
	const bool bNeedsWin = H.Goal == "CleanTank" || H.Goal == "CactusHug" || H.Goal == "Boss" || H.Goal == "BossInOneCar";
	if (!bNeedsWin) return H.Amount > 0 && Count(Game, H) >= H.Amount;
	if (!bWon || Game.WaveCount() < HatBox::RealRound) return false;
	if (H.Goal == "CleanTank") return !bEarlyHit;
	if (H.Goal == "CactusHug") return Count(Game, H) >= H.Amount;
	// On the moon the king is a mid-round boss. His defeat has to survive a save before the last wave.
	if (H.Name == "FishBowl") return Count(Game, H) > 0;
	if (H.Goal == "Boss") return Met.Contains(H.Foe);
	if (H.Goal == "BossInOneCar") return Met.Contains(H.Foe) && !bRescued;
	return false;
}

FString FTankHats::Told(const ARoundGame& Game, const FHatInfo& H) const
{
	if (Owns(H.Name)) return Worn() == H.Name ? TEXT("yours, and on the tank") : TEXT("yours");
	if (!H.bReady) return TEXT("can't be won yet");
	if (H.Map != Game.MapName()) return TEXT("to be won on another map");
	if (H.Goal == "CleanTank") return bEarlyHit ? TEXT("not in this round any more") : TEXT("still possible");
	if (H.Goal == "BossInOneCar") return bRescued ? TEXT("not in this round any more") : TEXT("still possible");
	if (H.Goal == "Boss") return TEXT("still possible");
	return FString::Printf(TEXT("%d of %d"), FMath::Min(Count(Game, H), H.Amount), H.Amount);
}

void FTankHats::Win(ARoundGame& Game, const FHatInfo& H)
{
	SetOwned(H.Name, true);
	const bool bPutOn = Worn().IsNone();
	if (bPutOn) Wear(H.Name);
	Fresh.Add(H.Name);
	bBounce = true;
	Game.News.Trick = Game.Crowd()->Clock();
	Game.News.TrickText = TEXT("New hat: ") + H.DisplayName;
	Game.News.TrickWorth = bPutOn ? TEXT("The tank puts it on right away") : TEXT("Pick it for the tank in the garage");
	Game.Noise2D("HatWon");
}

void FTankHats::WatchPlughole(ARoundGame& Game)
{
	const ABuggyPawn* Car = Game.Car();
	if (!Car) return;
	const float Rise = Car->GetState().Velocity.Z, Was = RiseWas;
	const double Clock = Game.Crowd()->Clock();
	RiseWas = Rise;
	// Whatever throws a car up tells nobody, so this looks for the push. Cannons, which aim at a place, don't count.
	if (Rise - Was < 500.f || Clock - SpatAt < 1.5) return;
	for (TActorIterator<AGeyser> It(Game.GetWorld()); It; ++It)
	{
		if (It->Seconds > 0.f || FVector::Dist2D(It->GetActorLocation(), Car->GetActorLocation()) > It->Radius + 500.) continue;
		SpatAt = Clock;
		++Spat;
		return;
	}
}

// ---------------------------------------------------------------- the saved round

void FTankHats::Save(FJsonObject& Into) const
{
	Into.SetNumberField(TEXT("tumbleweeds"), Bumped);
	Into.SetNumberField(TEXT("spat"), Spat);
	Into.SetNumberField(TEXT("queued"), Queued);
	Into.SetNumberField(TEXT("cheese"), Cheese);
	Into.SetBoolField(TEXT("earlyHit"), bEarlyHit);
	const TSharedRef<FJsonObject> Counts = MakeShared<FJsonObject>();
	for (const TPair<FName, int32>& M : More) Counts->SetNumberField(M.Key.ToString(), M.Value);
	Into.SetObjectField(TEXT("more"), Counts);
	Into.SetBoolField(TEXT("rescued"), bRescued);
}

void FTankHats::Load(const FJsonObject& O)
{
	double V = 0.0;
	if (O.TryGetNumberField(TEXT("tumbleweeds"), V) && FMath::IsFinite(V)) Bumped = FMath::RoundToInt32(FMath::Clamp(V, 0.0, 1e6));
	if (O.TryGetNumberField(TEXT("spat"), V) && FMath::IsFinite(V)) Spat = FMath::RoundToInt32(FMath::Clamp(V, 0.0, 1e6));
	if (O.TryGetNumberField(TEXT("queued"), V) && FMath::IsFinite(V)) Queued = FMath::RoundToInt32(FMath::Clamp(V, 0.0, 1e6));
	if (O.TryGetNumberField(TEXT("cheese"), V) && FMath::IsFinite(V)) Cheese = FMath::RoundToInt32(FMath::Clamp(V, 0.0, 10.0));
	const TSharedPtr<FJsonObject>* Counts = nullptr;
	if (O.TryGetObjectField(TEXT("more"), Counts))
		for (const FHatInfo& H : All()) if (!H.Goal.IsNone() && (*Counts)->TryGetNumberField(H.Goal.ToString(), V) && FMath::IsFinite(V)) More.Add(H.Goal, FMath::RoundToInt32(FMath::Clamp(V, 0.0, 1e6)));
	O.TryGetBoolField(TEXT("earlyHit"), bEarlyHit);
	O.TryGetBoolField(TEXT("rescued"), bRescued);
}

// ---------------------------------------------------------------- where it sits

FTransform FTankHats::Rest(ARoundGame& Game, EPlace At) const
{
	if (At == EPlace::Up) return HatBox::Up;
	if (At == EPlace::Down)
	{
		const FQuat Turn(FRotator(0, Turned, 0));
		return FTransform(Turn * HatBox::Down.GetRotation(), Turn.RotateVector(HatBox::Down.GetLocation()));
	}
	// The ground there may be higher or lower than under the tank.
	FTransform Out = HatBox::Floor;
	const FTransform Tank = Game.Tank()->GetActorTransform();
	const FVector There = Tank.TransformPosition(Out.GetLocation());
	FQuat Tilt;
	const double Bed = Game.Arms()->FloorAndSlope(FVector2f(There.X, There.Y), There.Z + 100.f, Tilt);
	const double Water = ADriveMap::WaterAt(Game.GetWorld());
	const double Ground = FMath::Max(Bed, Water);
	// Keep the hat's own tilt and the flat water surface. Its resting transform is local to the tank.
	if (AArsenal::bRestOnSlopes && Bed > Water && Tilt.GetUpVector().Z >= .8)
		Out.SetRotation(Tank.GetRotation().Inverse() * Tilt * Tank.GetRotation() * Out.GetRotation());
	Out.AddToTranslation(FVector(0, 0, Ground - Tank.GetLocation().Z));
	return Out;
}

void FTankHats::Prepare(ARoundGame& Game, bool bOpening)
{
	if (!Game.Arms()) return;
	const FName Wanted = Shown(), Equipped = Worn(), Map = Game.MapName();
	for (const FHatInfo& H : All())
	{
		if (H.Name != Wanted && H.Name != Equipped && !(bOpening && H.Map == Map && H.bReady)) continue;
		if (Game.Arms()->Art().Has(H.Piece)) continue;
		TSharedPtr<FPropArt>& Own = OwnArt.FindOrAdd(H.Map);
		if (!Own)
		{
			Own = MakeShared<FPropArt>();
			const FString File = FString::Printf(TEXT("hats-%s.json"), *H.Map.ToString());
			if (FPropArt::Exists(File)) Own->Setup(&Game, *File, true);
		}
		if (Own->HasModel(H.Piece) && !Own->IsHere(H.Piece)) Own->Prewarm(H.Piece);
	}
	LastHat = NAME_None;
	LastArt = nullptr;
}

FPropArt* FTankHats::ArtFor(FPropArt& Weapons, const FHatInfo& H) const
{
	if (Weapons.Has(H.Piece)) return &Weapons;
	const TSharedPtr<FPropArt>* Own = OwnArt.Find(H.Map);
	return Own && (*Own)->IsHere(H.Piece) ? Own->Get() : nullptr;
}

bool FTankHats::Available(ARoundGame& Game, const FHatInfo& H) const
{
	return Game.Arms() && ArtFor(Game.Arms()->Art(), H);
}

void FTankHats::Draw(ARoundGame& Game, FPropArt& Art)
{
	const FName Hat = Shown();
	if (LastHat != Hat)
	{
		LastHat = Hat;
		const FHatInfo* H = Hat.IsNone() ? nullptr : Find(Hat);
		LastPiece = H ? H->Piece : NAME_None;
		LastArt = H ? ArtFor(Art, *H) : nullptr;
	}
	// Empty the previous hat's pool too, including on a restart or when switching to no hat.
	for (const TPair<FName, TSharedPtr<FPropArt>>& O : OwnArt) O.Value->Begin();
	if (bShow && Game.Tank() && LastArt) Wear(Game, *LastArt, LastPiece); else bNew = true;
	for (const TPair<FName, TSharedPtr<FPropArt>>& O : OwnArt) O.Value->End();
}

void FTankHats::Wear(ARoundGame& Game, FPropArt& Art, FName Piece)
{
	const ATankActor* Tank = Game.Tank();
	const double Clock = Game.Crowd()->Clock();
	const float Dt = FMath::Clamp(float(Clock - Seen), 0.f, 0.1f);
	Seen = Clock;
	const FTransform Stands = Tank->GetActorTransform();
	// Past the end of its way the hat waits there while the face looks further round.
	const float Want = FMath::Clamp(float(FRotator::NormalizeAxis(Face)), HatBox::LeastTurn, HatBox::MostTurn);
	Turned = bNew ? Want : FMath::FInterpConstantTo(Turned, Want, Dt, 110.f);

	const EPlace To = PlaceFor(Look >= 0 ? Look : Game.TankLook());
	if (bNew) { bNew = false; bLanded = true; Place = To; MovedAt = -100; SeenHit = Game.News.TankHit; }
	else if (To != Place)
	{
		From = Now; Place = To; MovedAt = Clock; bLanded = false;
		Game.Noise("HatSlips", Stands.TransformPosition(Now.GetLocation()));
	}
	const FTransform End = Rest(Game, Place);
	const float Long = ASurprises::Num(Place == EPlace::Floor ? "HatFallSeconds" : "HatSlipSeconds"), T = FMath::Clamp(float(Clock - MovedAt) / FMath::Max(Long, 0.05f), 0.f, 1.f);
	if (T < 1.f)
	{
		// In an arc round the tank, because a straight line would go through it.
		const FVector A = From.GetLocation(), B = End.GetLocation();
		const float Eased = T * T * (3.f - 2.f * T), A0 = FMath::RadiansToDegrees(FMath::Atan2(A.Y, A.X)), A1 = FMath::RadiansToDegrees(FMath::Atan2(B.Y, B.X));
		const float Angle = FMath::DegreesToRadians(A0 + FMath::FindDeltaAngleDegrees(A0, A1) * Eased), Out = FMath::Lerp((float)A.Size2D(), (float)B.Size2D(), Eased);
		const float Hop = FMath::Sin(T * PI) * (Place == EPlace::Floor ? 250.f : 180.f);
		// Off the tank it falls, faster and faster.
		const double Z = FMath::Lerp(A.Z, B.Z, (double)(Place == EPlace::Floor ? T * T : Eased)) + Hop;
		Now = FTransform(FQuat::Slerp(From.GetRotation(), End.GetRotation(), Eased), FVector(FMath::Cos(Angle) * Out, FMath::Sin(Angle) * Out, Z));
	}
	else
	{
		Now = End;
		if (!bLanded)
		{
			bLanded = bBounce = true;
			if (Place == EPlace::Floor) Game.Fx()->Puff(Stands.TransformPosition(End.GetLocation()), 500.f, FLinearColor(0.86f, 0.78f, 0.62f), 0.7f);
		}
		if (Game.News.TankHit != SeenHit) { SeenHit = Game.News.TankHit; bBounce |= Clock - BouncedAt > ASurprises::Num("HatBounceRest"); }
		if (bBounce) { BouncedAt = Clock; Game.Noise("HatBounce", Stands.TransformPosition(End.GetLocation())); }
		bBounce = false;
	}
	// Its first and last picture is the hat at rest, so it can start again at any time.
	const float Since = float(Clock - BouncedAt);
	Art.Put(Piece, Now * Stands, "Hat_Bounce", Since >= 0.f && Since < 0.96f ? Since : 0.f, &Memo);
}
