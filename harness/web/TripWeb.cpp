// Road Trip to drive in a browser: the game's own C++ on the small engine, as WebAssembly. page.html draws what these functions hand out.
// It is for trying out how the mode plays, long before Unreal has the level. Nothing of the game knows about it.
#include "Stage.h"
#include "TripBot.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Camera/CameraComponent.h"
#include "EngineSound.h"
#include "FxField.h"
#include "LootField.h"
#include "PuffField.h"
#include "RoadTrip.h"
#include "SoundBoard.h"
#include "TripGround.h"
#include "TripSettings.h"
#include <cstdio>
#include <map>
#if defined(__EMSCRIPTEN__)
#include <emscripten.h>
#define OUT extern "C" EMSCRIPTEN_KEEPALIVE
#else
#define OUT extern "C"
#endif

namespace
{
	ARoadTrip* Trip = nullptr;
	std::vector<float> People, Things, Bits, Land, Head;
	std::string Text, Heard;
	TArray<float> Hum;
	std::vector<std::string> Names;
	std::map<const UStaticMesh*, int> NameOf;
	std::vector<UStaticMeshComponent*> Drawn;
	int32 Again = 0;
	std::map<int32, float> Healthy; std::vector<float> Hits;
	/** What everybody lost in this step, for the numbers above their heads: place, how much, and 1 for a knockout or 2 for a boss. */
	void Count()
	{
		std::map<int32, float> Now;
		for (const FSurfer& S : Trip->Crowd()->Surfers)
		{
			const float H = S.bDead ? 0.f : S.Health; Now[S.Id] = H; const auto Was = Healthy.find(S.Id);
			if (Was != Healthy.end() && Was->second - H >= .5f && Hits.size() < 6 * 400) for (const double V : { S.Pos.X, S.Pos.Y, S.Pos.Z + S.Lift + 190. * S.Size, double(Was->second - H), S.Info->bBoss ? 2. : H <= 0.f ? 1. : 0., double(S.Id) }) Hits.push_back(float(V));
		}
		Healthy.swap(Now);
	}
	bool bRobot = false; FTripBot Bot;

	FString Clean(const FString& S) { return S.Replace(TEXT("\\"), TEXT("\\\\")).Replace(TEXT("\""), TEXT("\\\"")).Replace(TEXT("\n"), TEXT(" ")); }
	void Say(const char* Key, const FString& V) { Text += (Text.size() > 1 ? ",\"" : "\"") + std::string(Key) + "\":\"" + ToUtf8(*Clean(V)) + "\""; }
	void Say(const char* Key, double V) { char B[64]; std::snprintf(B, sizeof B, "%.5g", V); Text += (Text.size() > 1 ? ",\"" : "\"") + std::string(Key) + "\":" + B; }

	int NameFor(const UStaticMesh* M)
	{
		const auto It = NameOf.find(M); if (It != NameOf.end()) return It->second;
		Names.push_back(ToUtf8(*M->GetName())); return NameOf[M] = int(Names.size()) - 1;
	}
	/** Name, place, turn, size, then what the game's own shader gets: last movement's frame, this one's, how far between both, flash, ice, wet, and how much of it is there. */
	void Put(std::vector<float>& To, const UStaticMesh* M, const FTransform& X, const float* D = nullptr, int32 Floats = 0)
	{
		const FVector P = X.GetLocation(), S = X.GetScale3D(); const FQuat Q = X.GetRotation();
		if (P.Z < -50000 || S.GetAbsMax() < .001) return; // a hidden one of a pool
		for (const double V : { double(NameFor(M)), P.X, P.Y, P.Z, Q.X, Q.Y, Q.Z, Q.W, S.X, S.Y, S.Z }) To.push_back(float(V));
		float Look[7] = { 0, 0, 1, 0, 0, 0, 1 };
		if (Floats == 9) { Look[0] = D[0]; Look[1] = D[1]; Look[2] = D[2]; Look[3] = D[4]; Look[4] = D[5]; Look[5] = D[6]; Look[6] = D[8]; } // ACrowd::Draw
		else if (Floats == 4) { Look[0] = Look[1] = D[0]; Look[3] = D[3]; Look[6] = D[2]; } // FPropArt
		else if (Floats == 6) { Look[0] = D[2]; Look[1] = D[0]; Look[2] = D[3]; Look[3] = D[4]; Look[6] = D[5]; } // FMergedArt
		To.insert(To.end(), Look, Look + 7);
	}
}

/** Starts a trip. Number is its seed, and Pair keeps it to beach and moon. */
OUT int trip_open(int Number, int Pair)
{
	static bool bAwake = false;
	if (!bAwake) { bAwake = true; GLogLevel = ELogVerbosity::Type(2); FHarnessFiles::Saved = "/saved/"; FStage::Wake("/game");
		USoundBoard::Heard = [](const FString& File, const FVector* At, float Volume, float Pitch) { char B[200]; std::snprintf(B, sizeof B, "%s %.3g %.3g %d %.0f %.0f %.0f\n", ToUtf8(*File).c_str(), Volume, Pitch, At ? 1 : 0, At ? At->X : 0., At ? At->Y : 0., At ? At->Z : 0.); if (Heard.size() < 8000) Heard += B; }; }
	Trip = nullptr; Healthy.clear(); Hits.clear(); Drawn.clear(); NameOf.clear(); Names.clear(); Again = 0;
	if (!FStage::LoadMap("/maps", TEXT("Blank"))) return 0;
	FStage::Open(FString::Printf(TEXT("-TripSeed=%d%s"), Number, Pair ? TEXT(" -TripPair") : TEXT("")), 1);
	Trip = ARoadTrip::In(FStage::World);
	if (!Trip || !Trip->Ground) return 0;
	Trip->Car()->bAutoDrive = true;
	return 1;
}

/** One picture's worth of the game. */
OUT int trip_step(float Dt, float Gas, float Steer, int Boost, int Drift)
{
	if (!Trip) return 0;
	FBuggyInput& In = Trip->Car()->AutoInput;
	In.Throttle = Gas; In.Steer = Steer; In.bBoost = Boost; In.bDrift = Drift;
	if (bRobot) Bot.Drive(*Trip, Dt);
	FStage::World->Step(Dt);
	if (FStage::bQuit) { Trip = nullptr; return 0; }
	Count();
	return 1;
}

OUT void trip_robot(int On) { bRobot = On; Bot = FTripBot(); }
/** The keys of the cards, the pause and the end, by Unreal's name. Nothing else goes this way. */
OUT int trip_key(const char* Name) { return Trip && Trip->Press(FKey(FName(FString(Name)))); }
OUT void trip_do(int What, int Which)
{
	if (!Trip) return;
	if (What == 0) Trip->GiveLevel(); else if (What == 1) Trip->CrossRoad(); else if (What == 2) Trip->SendPrize(); else if (What == 3) Trip->SkipToBoss(); else if (What == 4) Trip->Visit(Which);
}
/** The lines of the F1 page that change how it feels. */
OUT void trip_set(int What, float V)
{
	using namespace TripSettings;
	if (What == 0) Density = V; else if (What == 1) Speed = V; else if (What == 2) XpRate = V; else if (What == 3) RowTime = V; else if (What == 4) Tricks = V; else if (What == 5) bPowers = V > 0; else if (What == 6) bChases = V > 0; else if (What == 7) BossPeriod = V; else if (What == 8) Limit = int32(V); else if (What == 9) Tough = V; else if (What == 10) BossTough = V;
}

/** Camera and car: place and turn of each, then how wide the camera sees. */
OUT const float* trip_head()
{
	Head.clear(); if (!Trip) return nullptr;
	const APlayerCameraManager* Eye = FStage::World->GetFirstPlayerController()->PlayerCameraManager;
	const auto Add = [](const FVector& P, const FQuat& Q) { for (const double V : { P.X, P.Y, P.Z, Q.X, Q.Y, Q.Z, Q.W }) Head.push_back(float(V)); };
	Add(Eye->GetCameraLocation(), Eye->GetCameraRotation().Quaternion());
	Add(Trip->Car()->GetActorLocation(), Trip->Car()->GetActorQuat());
	Head.push_back(Trip->Car()->Camera->FieldOfView);
	return Head.data();
}

/** Everybody on foot, ten numbers each. */
OUT const float* trip_people(int* N)
{
	People.clear();
	if (Trip)
	{
		ACrowd& C = *Trip->Crowd();
		// Between two steps of the crowd, like when the game draws them.
		Trip->Beat.Show(C);
		for (const FSurfer& S : C.Surfers)
		{
			const double Gone = S.bDead ? S.GoneAt - C.Clock() : 9.;
			const int32 Sort = S.Info->bBoss ? 5 : S.Id == Trip->HuntId ? 4 : S.bChestCarrier ? 3 : S.Info->bHuntsCar ? 2 : S.bRodeToCar && S.SoftUntil > C.Clock() ? 1 : 0;
			for (const double V : { S.Pos.X, S.Pos.Y, S.Pos.Z + S.Lift, double(S.Yaw), double(S.Tilt), double(S.Spin), double(S.Size * (S.Info->bBoss ? 5.f : 1.8f)), double(Sort), double(S.Flash), Gone, double(S.Mood), double(S.Id) }) People.push_back(float(V));
		}
		Trip->Beat.Hide(C);
	}
	*N = int(People.size() / 12); return People.data();
}

/** Everything the game shows with a model of its own: the car's parts, weapons, what they throw, chests and splashes, and the crowd. Eighteen numbers each, see Put(). */
OUT const float* trip_things(int* N)
{
	Things.clear();
	if (Trip)
	{
		if (Again-- <= 0)
		{
			Again = 30; Drawn.clear();
			for (UObject* O : GAllObjects_)
				if (UStaticMeshComponent* M = O && !O->bGarbage_ && !O->bDefault_ ? Cast<UStaticMeshComponent>(O) : nullptr; M && M->GetOwner() && M->GetOwner() != Trip) Drawn.push_back(M);
		}
		for (UStaticMeshComponent* M : Drawn)
		{
			if (M->bGarbage_ || !M->GetStaticMesh() || !M->IsVisible() || M->GetOwner()->IsHidden()) continue;
			if (const auto* Many = Cast<UInstancedStaticMeshComponent>(M)) 
			{
				const int32 Floats = Many->NumCustomDataFloats; const TArray<float>& D = Many->PerInstanceSMCustomData;
				for (int32 i = 0; i < Many->Where_.Num(); ++i) Put(Things, M->GetStaticMesh(), Many->Where_[i] * M->GetComponentTransform(), D.Num() >= (i + 1) * Floats ? D.GetData() + i * Floats : nullptr, D.Num() >= (i + 1) * Floats ? Floats : 0);
			}
			else Put(Things, M->GetStaticMesh(), M->GetComponentTransform());
		}
	}
	*N = int(Things.size() / 18); return Things.data();
}
OUT const float* trip_hits(int* N) { static std::vector<float> Out; Out.swap(Hits); Hits.clear(); *N = int(Out.size() / 6); return Out.data(); }
OUT int trip_names() { return int(Names.size()); }
OUT const char* trip_name(int i) { return Names[i].c_str(); }

/** What has no model: stars, chests, water in the air, rings and dust. Kind, place, size and colour: eight numbers each. */
OUT const float* trip_bits(int* N)
{
	Bits.clear();
	if (Trip)
	{
		const auto Add = [](int Kind, const FVector& P, double Size, const FLinearColor& C) { for (const double V : { double(Kind), P.X, P.Y, P.Z, Size, double(C.R), double(C.G), double(C.B) }) Bits.push_back(float(V)); };
		for (const FXpDrop& D : Trip->Stars()) Add(0, D.At, 30. + 6. * FMath::Sqrt(D.Xp), FLinearColor(1.f, .75f, .1f));
		for (const FChest& B : Trip->Loot()->Chests()) if (!B.bLeaving) Add(B.bGold ? 2 : 1, B.At, 130., FLinearColor(.8f, .35f, .1f));
		AFxField& F = *Trip->Effects;
		for (const FFxShot& S : F.Shots) { const double A = FMath::Clamp(S.Time / FMath::Max(S.Flight, .01f), 0.f, 1.f); Add(3, FMath::Lerp(S.From, S.Follow ? S.Follow() : S.To, A) + FVector(0, 0, 4. * S.Arch * A * (1. - A)), S.Size, FLinearColor(.2f, .7f, 1.f)); }
		for (const AFxField::FRing& R : F.Rings) { const float A = FMath::Clamp(R.Time / FMath::Max(R.Seconds, .01f), 0.f, 1.f); Add(4, R.At, R.Radius * A, R.Color * (1.f - A * .7f)); }
		for (UPuffField* P : { Trip->Car()->Puffs.Get(), Trip->Car()->Dust.Get() }) if (P) for (const FPuff& Q : P->Puffs) { const float A = Q.Age / FMath::Max(Q.Life, .01f); if (A < 1.f) Add(5, Q.Pos, Q.Size * FMath::Lerp(1.f, Q.Grow, A), Q.Color); }
	}
	*N = int(Bits.size() / 8); return Bits.data();
}

/** One tile of the land, 33 by 33: height and colour in turn, then six numbers for everything on it: model, place, turn and size. land.js draws it. */
OUT const float* trip_land(int X, int Y, int* N)
{
	Land.clear();
	if (Trip)
	{
		TArray<FVector> P; TArray<FColor> C; TArray<FLandThing> T; const FLandScenery& S = Trip->Ground->Scenery(); FTripGround::MakeTile(*Trip->Land, S, FIntPoint(X, Y), P, C, T);
		for (int32 i = 0; i < P.Num(); ++i) for (const float V : { float(P[i].Z), C[i].R / 255.f, C[i].G / 255.f, C[i].B / 255.f }) Land.push_back(V);
		for (const FLandThing& Q : T) for (const float V : { float(Q.Model), float(Q.At.X), float(Q.At.Y), float(Q.At.Z) - S.Models()[Q.Model].Sink * 100.f, Q.Yaw, Q.Scale }) Land.push_back(V);
	}
	*N = int(Land.size()); return Land.data();
}
/** The big sights far and near, nine numbers each: patch, model, place, turn, size, and whether it has paid out. */
OUT const float* trip_sights(int* N)
{
	static std::vector<float> Out; Out.clear();
	if (Trip) { TArray<TPair<FIntPoint, FLandThing>> All; Trip->Ground->AllSights(All); for (const auto& Q : All) { const FLandThing& T = Q.Value; for (const float V : { float(Q.Key.X), float(Q.Key.Y), float(T.Model), float(T.At.X), float(T.At.Y), float(T.At.Z) - Trip->Ground->Scenery().Models()[T.Model].Sink * 100.f, T.Yaw, T.Scale, float(Trip->DoneStops.Contains(Q.Key)) }) Out.push_back(V); } }
	*N = int(Out.size()); return Out.data();
}
/** What topples right now, seven numbers each: tile, which thing on it, and how far it has turned over. */
OUT const float* trip_fell(int* N)
{
	static std::vector<float> Out; Out.clear();
	if (Trip) for (const FLandFall& F : Trip->Ground->Falling()) for (const float V : { float(F.Tile.X), float(F.Tile.Y), float(F.Slot), float(F.Turn.X), float(F.Turn.Y), float(F.Turn.Z), float(F.Turn.W) }) Out.push_back(V);
	*N = int(Out.size()); return Out.data();
}

/** Everything that is written on the screen. */
OUT const char* trip_text()
{
	Text = "{"; if (!Trip) return "{}";
	const ARoadTrip& R = *Trip; const FBuggyState& S = R.Buggy->GetState(); const ALootField& Chest = *R.Loot();
	Say("time", R.News.RoundSeconds); Say("level", R.Rank); Say("xp", R.Xp); Say("need", R.Need()); Say("kills", R.News.Kills); Say("alive", R.Surfers->Alive());
	Say("health", R.Health / FMath::Max(R.MaxHealth, 1.f)); Say("boost", S.Boost); Say("boosting", S.bBoosting); Say("kmh", S.Velocity.Size2D() * .036); Say("chain", R.Chain); Say("air", S.GroundedWheels == 0);
	Say("zone", R.ZoneIndex); Say("land", R.Land->AllZones()[R.ZoneIndex].DisplayName); Say("next", R.Forecast); if (!R.StopName.IsEmpty()) { Say("stop", R.StopName); Say("stopMetres", R.StopMetres); Say("stopTurn", R.StopTurn); Say("stopHeld", R.StopHeld / FMath::Max(TripSettings::Hold, .1f)); } Say("bosses", R.BossCount); Say("goal", TripSettings::BossGoal);
	Say("over", R.IsOver()); Say("finish", R.bAtFinish); Say("paused", R.bPauseTrip); Say("won", R.bWonTrip); if (R.NoticeLeft > 0) Say("say", R.Notice);
	if (const FSurfer* B = R.Surfers->Find(R.BossId)) { Say("boss", B->Info->DisplayName); Say("bossHealth", B->Health / B->MaxHealth); }
	std::string All;
	for (const FCarried& W : R.Weapons->Load.Weapons) if (const FWeaponInfo* I = R.Weapons->Load.Weapon(W.Name)) All += (All.empty() ? "[\"" : ",[\"") + ToUtf8(*W.Name.ToString()) + "\",\"" + ToUtf8(*Clean(I->DisplayName)) + "\"," + std::to_string(W.Level) + "]";
	for (const FCarried& W : R.Weapons->Load.Effects) if (const FEffectInfo* I = R.Weapons->Load.Effect(W.Name)) All += (All.empty() ? "[\"" : ",[\"") + ToUtf8(*W.Name.ToString()) + "\",\"" + ToUtf8(*Clean(I->DisplayName)) + "\"," + std::to_string(W.Level) + ",1]";
	Text += ",\"has\":[" + All + "]";
	if (R.IsOver() || R.bAtFinish || R.bPauseTrip)
	{
		TArray<TPair<FName, float>> Most; for (const auto& D : R.Weapons->Dealt) if (D.Value >= 1.f) Most.Add({ D.Key, D.Value });
		Most.Sort([](const TPair<FName, float>& A, const TPair<FName, float>& B) { return A.Value > B.Value; }); std::string L;
		for (const auto& D : Most) { const FWeaponInfo* I = R.Weapons->Load.Weapon(D.Key); char B[32]; std::snprintf(B, sizeof B, "%.0f", D.Value); L += (L.empty() ? "[\"" : ",[\"") + ToUtf8(*D.Key.ToString()) + "\",\"" + ToUtf8(*Clean(I ? I->DisplayName : D.Key.ToString())) + "\"," + B + "]"; }
		Text += ",\"dealt\":[" + L + "]";
	}
	if (Chest.IsPicking())
	{
		Say("picked", R.SelectedCard); Say("cards", FString(!Chest.Asks().IsEmpty() ? TEXT("Merge weapons?") : Chest.IsFullChest() ? TEXT("One for the road") : R.bLevelPick ? TEXT("Level up!") : TEXT("Treasure!")));
		std::string L; const auto Card = [&L](const FString& A, const FString& B, const FString& C, const FString& Icon = FString()) { L += (L.empty() ? "[\"" : ",[\"") + ToUtf8(*Clean(A)) + "\",\"" + ToUtf8(*Clean(B)) + "\",\"" + ToUtf8(*Clean(C)) + "\",\"" + ToUtf8(*Icon) + "\"]"; };
		const FLoadout& Load = R.Weapons->Load;
		if (!Chest.Asks().IsEmpty()) { for (int32 i = 0; i < FMath::Min(Chest.Asks().Num(), 3); ++i) if (const FWeaponInfo* I = Load.Weapon(Chest.Asks()[i])) Card(I->DisplayName, I->What, TEXT("Merge"), Chest.Asks()[i].ToString()); Card(TEXT("Keep both"), TEXT("Leave them separate and pick an upgrade."), TEXT("")); }
		else if (Chest.IsFullChest()) { Card(TEXT("Repair 28%"), TEXT("Patch the car up here and now."), TEXT(""), TEXT("Repair")); Card(TEXT("Refill boost"), TEXT("Fill the tank for your next escape."), TEXT("")); Card(TEXT("Clear the road"), TEXT("Hit everybody within 32 metres."), TEXT("")); }
		else for (const FOffer& O : Chest.Offers())
		{
			const FWeaponInfo* W = Load.Weapon(O.Name); const FEffectInfo* E = Load.Effect(O.Name);
			Card(W ? W->DisplayName : E ? E->DisplayName : O.Name.ToString(), W ? W->What : E ? E->What : FString(), O.bEvolves ? FString(TEXT("Evolves now")) : FString::Printf(TEXT("%s, level %d"), O.bEffect ? TEXT("Effect") : TEXT("Weapon"), O.To), O.Name.ToString());
		}
		Text += ",\"deck\":[" + L + "]";
	}
	Text += "}"; return Text.c_str();
}

/** What began to sound since the last time: file, loudness, pitch, whether it has a place, and the place. Then a line with a star for each loop and piece of music that runs, with its loudness. */
OUT const char* trip_sounds()
{
	Text = std::move(Heard); Heard.clear();
	if (Trip) for (const auto& S : Trip->Sounds->All) if (S.Value.Level > 0.f && !S.Value.Files.IsEmpty()) { char B[160]; std::snprintf(B, sizeof B, "* %s %.3g\n", ToUtf8(*S.Value.Files[0].GetAssetName()).c_str(), S.Value.Level); Text += B; }
	return Text.c_str();
}
/** The engine, the tires and the wind, made by the game sample by sample. */
OUT const float* trip_hum(int Num, int Rate) { Hum.Reset(); if (Trip) Trip->Car()->GetSound()->Render(Hum, Num, Rate); else Hum.SetNumZeroed(Num); return Hum.GetData(); }
int main() { return 0; }
