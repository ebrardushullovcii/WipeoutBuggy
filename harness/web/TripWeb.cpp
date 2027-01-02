// Road Trip to drive in a browser: the game's own C++ on the small engine, as WebAssembly. page.html draws what these functions hand out.
// It is for trying out how the mode plays, long before Unreal has the level. Nothing of the game knows about it.
#include "Stage.h"
#include "TripSave.h"
#include "SafeFile.h"
#include "TripBook.h"
#include "TripBot.h"
#include "TripTips.h"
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
	ARoadTrip* Trip = nullptr; bool bOwnKeys = false;
	/** What is really held down, by the key's name, for the keys that the player set. The game forgets its own when a page opens. */
	std::map<std::string, float> Holds;
	void Drive(FBuggyInput& In)
	{
		const FGameSettings& Set = FGameSettings::Get(); const auto Of = [&](EAct A) { float V = 0.f; for (const bool bPad : { false, true }) if (const auto It = Holds.find(ToUtf8(*Set.KeyOf(A, bPad).GetFName().ToString())); It != Holds.end()) V = FMath::Max(V, It->second); return V; };
		const auto Is = [](const char* N) { const auto It = Holds.find(N); return It == Holds.end() ? 0.f : It->second; };
		In.Throttle = FMath::Clamp(FMath::Max(Of(EAct::Go), Is("Up")) - FMath::Max(Of(EAct::Brake), Is("Down")), -1.f, 1.f);
		In.Steer = FMath::Clamp(FMath::Max(Of(EAct::Right), Is("Right")) - FMath::Max(Of(EAct::Left), Is("Left")) + Is("Gamepad_LeftX"), -1.f, 1.f);
		In.bBoost = Of(EAct::Boost) > .5f || Is("RightShift") > .5f; In.bDrift = Of(EAct::Drift) > .5f;
	}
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
		else if (Floats == 5) // a disc on the ground, a beam or a puff: its colour, how solid it is and how it glows. The page paints the warnings itself, right on the land.
		{
			if (M->GetName() == TEXT("Plane") && D[0] == 1.f && ((D[1] == .1f && D[2] == .07f) || (D[1] == .3f && D[2] == .05f) || (D[1] == .85f && D[2] == .6f))) { To.resize(To.size() - 11); return; }
			Look[0] = D[0]; Look[1] = D[1]; Look[2] = D[2]; Look[3] = D[4]; Look[4] = D[3];
		}
		else if (Floats == 4) { Look[0] = Look[1] = D[0]; Look[3] = D[3]; Look[6] = D[2]; } // FPropArt
		else if (Floats == 6) { Look[0] = D[2]; Look[1] = D[0]; Look[2] = D[3]; Look[3] = D[4]; Look[6] = D[5]; } // FMergedArt
		To.insert(To.end(), Look, Look + 7);
	}
}

/** The game has to know its folder before anything is asked of it, also before the first trip: the page hands over the unlocks first. */
static void Awake()
{
	static bool bAwake = false;
	if (!bAwake) { bAwake = true; GLogLevel = ELogVerbosity::Type(2); FHarnessFiles::Saved = "/saved/"; FStage::Wake("/game");
		USoundBoard::Heard = [](const FString& File, const FVector* At, float Volume, float Pitch) { char B[200]; std::snprintf(B, sizeof B, "%s %.3g %.3g %d %.0f %.0f %.0f\n", ToUtf8(*File).c_str(), Volume, Pitch, At ? 1 : 0, At ? At->X : 0., At ? At->Y : 0., At ? At->Z : 0.); if (Heard.size() < 8000) Heard += B; }; }
}

/** Starts a trip. Number is its seed, and Pair keeps it to beach and moon. */
OUT int trip_open(int Number, int Pair)
{
	Awake();
	Trip = nullptr; Healthy.clear(); Hits.clear(); Drawn.clear(); NameOf.clear(); Names.clear(); Again = 0;
	if (!FStage::LoadMap("/maps", TEXT("Blank"))) return 0;
	FStage::Open(FString::Printf(TEXT("-TripSeed=%d%s"), Number, Pair ? TEXT(" -TripPair") : TEXT("")), 1);
	Trip = ARoadTrip::In(FStage::World);
	if (!Trip || !Trip->Ground) return 0;
	Trip->Car()->bAutoDrive = true; FStage::Wanted = NAME_None;
	return 1;
}

/** One picture's worth of the game. */
OUT int trip_step(float Dt, float Gas, float Steer, int Boost, int Drift)
{
	if (!Trip) return 0;
	FBuggyInput& In = Trip->Car()->AutoInput;
	In.Throttle = Gas; In.Steer = Steer; In.bBoost = Boost; In.bDrift = Drift;
	if (bOwnKeys) Drive(In);
	if (bRobot) Bot.Drive(*Trip, Dt);
	FStage::World->Step(Dt * Trip->Pace()); // what the controller does with the engine's clock
	if (FStage::bQuit) { Trip = nullptr; return 0; }
	Count();
	// The game plays this when its own cards turn round. Here the page draws them.
	static bool bWas = false; const bool bIs = Trip->Loot() && Trip->Loot()->IsPicking();
	if (bIs && !bWas) { int32 Best = 0; for (const FTripCard& C : Trip->Meta.Cards(*Trip)) Best = FMath::Max(Best, C.bEvolves ? 2 : C.Rarity); if (Best) Trip->Noise2D(Best > 1 ? "LootEpic" : "LootRare"); }
	bWas = bIs;
	return 1;
}

OUT void trip_robot(int On) { bRobot = On; Bot = FTripBot(); }
/** The game's own screens and keys, as on the PC: with them the page only draws what the game paints. */
TSharedRef<SWidget> TripScreen(ATripHud* Hud);
namespace { TSharedPtr<SWidget> Screen; TWeakObjectPtr<ARoadTrip> ScreenOf; APlayerController* Hands() { return Trip ? FStage::World->GetFirstPlayerController() : nullptr; } }
OUT void trip_picture(const char* Name, int W, int H) { FSlateTape::Pictures[Name] = { Name, W, H }; }
OUT void trip_font(int Face, float Up, float Down, const float* Wide) { FSlateTape::Up[Face] = Up; FSlateTape::Down[Face] = Down; std::copy(Wide, Wide + 256, FSlateTape::Wide[Face]); }
OUT const char* trip_screen(float W, float H, float Dt)
{
	if (!Trip) return "";
	static bool bFonts = false; if (!bFonts) { bFonts = true; for (const char* F : { "BowlbyOne-Regular", "BarlowSemiCondensed-Bold", "BarlowSemiCondensed-ExtraBold", "BarlowSemiCondensed-Black" }) FHarnessFiles::Put(FHarnessFiles::Project + "/Content/UI/Fonts/" + F + ".ttf", ""); }
	if (ScreenOf.Get() != Trip || !Screen) { APlayerController* C = Hands(); C->GetLocalPlayer()->ViewportClient = NewObject<UGameViewportClient>(FStage::World); ATripHud* Hud = FStage::World->SpawnActor<ATripHud>(); Hud->SetOwner(C); Screen = TripScreen(Hud); ScreenOf = Trip; }
	const float Scale = FMath::Max(.4f, FMath::Min(W / 1920.f, H / 1080.f)); const FVector2f Size(W / Scale, H / Scale);
	FSlateTape Tape; FSlateTape::On = &Tape; const FGeometry Geo = FGeometry::MakeRoot(Size, FSlateLayoutTransform(1.f)); FSlateWindowElementList List;
	Screen->Tick(Geo, FApp::GetCurrentTime(), Dt); Tape.Items.clear(); Screen->OnPaint(FPaintArgs(), Geo, FSlateRect(0, 0, Size.X, Size.Y), List, 0, FWidgetStyle(), true); FSlateTape::On = nullptr;
	static std::string Out; Out.clear(); for (const auto& I : Tape.InOrder()) { Out += I.Js; Out += '\n'; }
	return Out.c_str();
}
/** Which tips are known, for the browser to keep: names with commas. Was puts them back. */
OUT const char* trip_told(const char* Was)
{ Awake();
	static std::string Out; if (Was && *Was) for (const FName Tip : FTripTips::Names()) if (("," + std::string(Was) + ",").find("," + ToUtf8(*Tip.ToString()) + ",") != std::string::npos && !FTripTips::WasTold(Tip)) FTripTips::Tell(Tip);
	Out.clear(); for (const FName Tip : FTripTips::Names()) if (FTripTips::WasTold(Tip)) Out += (Out.empty() ? "" : ",") + ToUtf8(*Tip.ToString()); return Out.c_str();
}
/** A key of the keyboard, the mouse or a gamepad goes down or up. */
OUT void trip_press(const char* Name, int Down, float Much) { if (Down) Holds[Name] = Much; else Holds.erase(Name); if (Down && Trip && !Trip->Pages.WantsMouse(*Trip) && FGameSettings::Get().KeyOf(EAct::Reset, false) == FKey(FName(FString(Name)))) Trip->Car()->Recover(); if (APlayerController* C = Hands()) C->InputKey(FInputKeyEventArgs::CreateSimulated(FKey(FName(FString(Name))), Down ? IE_Pressed : IE_Released, Much)); }
OUT void trip_mouse(float X, float Y) { if (Trip) Trip->Pages.MouseMoved(*Trip, FVector2f(X, Y)); }
OUT void trip_own_keys(int On) { bOwnKeys = On; }
/** The next trip begins at the game's own start page. */
OUT void trip_front() { FTripPages::bFirst = true; }
/** Bits: 1 something can be clicked, 2 the garage is open. Then what the game wants after the end: 4 another trip, 8 the title. */
OUT int trip_state() { return (Trip && Trip->Pages.WantsMouse(*Trip) ? 1 : 0) + (Trip && Trip->Pages.IsOpen() ? 2 : 0) + (Trip || FStage::Wanted.IsNone() ? 0 : FStage::Wanted.ToString().Contains(TEXT("Blank")) ? 4 : 8); }

/** The keys of the cards, the pause and the end, by Unreal's name. Nothing else goes this way. */
OUT int trip_key(const char* Name) { return Trip && Trip->Press(FKey(FName(FString(Name)))); }
OUT void trip_do(int What, int Which)
{
	if (!Trip) return;
	if (What == 15) Trip->HealCar(Trip->CarMax()); else if (What == 0) Trip->GiveLevel(); else if (What == 1) Trip->CrossRoad(); else if (What == 2) Trip->SendPrize(); else if (What == 3) Trip->SkipToBoss(); else if (What == 4) Trip->Visit(Which); else if (What == 5) Trip->Foes.GoEndless(*Trip); else if (What == 6) Trip->Foes.SendElite(*Trip); else if (What == 7) { const auto All = FTripFoes::Events(); if (All.Num()) Trip->Foes.Event(*Trip, All[FMath::RandRange(0, All.Num() - 1)]); } else if (What == 8) FTripBook::Get().Pay(Which); else if (What == 9) Trip->bWonTrip = Trip->bAtFinish = true; else if (What == 10) Trip->Journey.Open(*Trip); else if (What == 11) Trip->Journey.Take(*Trip, Which); else if (What == 12) Trip->Jobs.Offer(*Trip, FTripJobs::All().IsValidIndex(Which) ? FTripJobs::All()[Which].Name : FName()); else if (What == 13) Trip->Jobs.Start(*Trip);
}
/** One boss of data/trip_bosses.csv, or one of the events, by name. */
OUT void trip_send(const char* Name) { if (!Trip) return; const FName What{ FString(Name) }; for (const FTripBossInfo& B : Trip->Foes.Bosses) if (B.Name == What) { Trip->CallBoss(What); return; } if (!Trip->Shows.Begin(*Trip, What)) Trip->Foes.Event(*Trip, What); }
/** The lines of the F1 page that change how it feels. */
OUT void trip_set(int What, float V)
{
	using namespace TripSettings;
	if (What == 0) Density = V; else if (What == 1) Speed = V; else if (What == 2) XpRate = V; else if (What == 3) RowTime = V; else if (What == 4) Tricks = V; else if (What == 5) bPowers = V > 0; else if (What == 6) bChases = V > 0; else if (What == 7) BossPeriod = V; else if (What == 8) Limit = int32(V); else if (What == 9) Tough = V; else if (What == 10) BossTough = V; else if (What == 11) GoalSeconds = V * 60.f; else if (What == 12) Danger = V; else if (What == 13) Warning = V; else if (What == 14) Overtime = V; else if (What == 15) Keep = V; else if (What == 16) Jumpers = int32(V); else if (What == 17) JumpHits = V; else if (What == 18) JumpWarning = V; else if (What == 19) Surrounded = V;
}

/** Camera and car: place and turn of each, then how wide the camera sees. */
OUT const float* trip_head()
{
	Head.clear(); if (!Trip) return nullptr;
	const APlayerCameraManager* Eye = FStage::World->GetFirstPlayerController()->PlayerCameraManager;
	const auto Add = [](const FVector& P, const FQuat& Q) { for (const double V : { P.X, P.Y, P.Z, Q.X, Q.Y, Q.Z, Q.W }) Head.push_back(float(V)); };
	Add(Eye->GetCameraLocation(), Eye->GetCameraRotation().Quaternion());
	const ABuggyPawn& Car = *Trip->Car(); Add(Car.Body->GetComponentLocation(), Car.GetActorQuat()); // the model stands on its underside, the actor's own place is the middle of the hull
	Head.push_back(Trip->Car()->Camera->FieldOfView);
	float Large = 1.f; for (const UStaticMeshComponent* M : Drawn) if (!M->bGarbage_ && M->GetOwner() == Trip->Car() && M->GetStaticMesh() && M->GetStaticMesh()->GetName() == TEXT("Body")) Large = float(M->GetComponentTransform().GetScale3D().Z);
	Head.push_back(Large);
	for (int32 i = 0; i < 4; ++i) // the wheels: how far each has moved up, which way it steers and how fast it turns
	{
		const FBuggyWheelState& W = Car.GetState().Wheels[i]; const float Down = Car.Tuning().TravelDown * 100.f;
		Head.push_back(FMath::Clamp(W.Lift, 0.f, Down + Car.Tuning().TravelUp * 100.f + 4.f) - Down); Head.push_back(i < 2 ? Car.GetState().SteerAngle : 0.f); Head.push_back(W.SpinSpeed);
	}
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
				if (UStaticMeshComponent* M = O && !O->bGarbage_ && !O->bDefault_ ? Cast<UStaticMeshComponent>(O) : nullptr; M && M->GetOwner() && (M->GetOwner() != Trip || !Cast<UInstancedStaticMeshComponent>(M) || Cast<UInstancedStaticMeshComponent>(M)->NumCustomDataFloats == 4) && M->GetOwner()->GetWorld() == FStage::World) Drawn.push_back(M); // an earlier trip may still be around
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
/** Where something is about to hit, eleven numbers each: kind (0 circle, 1 lane, 2 front), place, way, radius, length, how far along it is, where the front runs, how solid it looks, and whether it hurts. */
OUT const float* trip_dangers(int* N)
{
	static std::vector<float> Out; Out.clear();
	if (Trip)
	{
		const double Now = Trip->Crowd()->Clock();
		for (const FTripDanger& D : Trip->Enemies().Dangers)
			for (const double V : { double(D.Kind), double(D.At.X), double(D.At.Y), double(D.Way.X), double(D.Way.Y), double(D.Radius), double(D.Length), double(D.Share(Now)), double(D.Front(Now)), FMath::Clamp(FMath::Min((Now - D.Born) * 6., (D.Ends - Now) * 5.), 0., 1.), D.Damage > 0 ? 1. : 0. }) Out.push_back(float(V));
	}
	*N = int(Out.size() / 11); return Out.data();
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
		for (const FTripCoin& Coin : Trip->Meta.Money.Coins) Add(6, Coin.Fly < 0.f ? Coin.At : FMath::Lerp(Coin.At, Trip->Car()->GetActorLocation() + FVector(0, 0, 60), double(FMath::Clamp(Coin.Fly, 0.f, 1.f))), 100. * FMath::Min(1.6f, .8f + Coin.Worth * .1f), FLinearColor(1.f, .75f, .1f));
		AFxField& F = *Trip->Effects;
		for (const FFxShot& S : F.Shots) { const double A = FMath::Clamp(S.Time / FMath::Max(S.Flight, .01f), 0.f, 1.f); Add(S.Look == EFxLook::Heat ? 7 : 3, FMath::Lerp(S.From, S.Follow ? S.Follow() : S.To, A) + FVector(0, 0, 4. * S.Arch * A * (1. - A)), S.Look == EFxLook::Heat ? S.Size * 2.6 : S.Size, FLinearColor(.2f, .7f, 1.f)); }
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
/** Dirt roads on the same 33 by 33 corners: metres to the middle of the nearest one, with a sign for its two sides, and how much of a road there is here. */
OUT const float* trip_roads(int X, int Y, int* N)
{
	static std::vector<float> Out; Out.clear();
	if (Trip) for (int32 j = 0; j < 33; ++j) for (int32 i = 0; i < 33; ++i)
	{
		const FVector2D At(X * 9600. + i * 300., Y * 9600. + j * 300.); const FLandZone& Z = Trip->Land->ZoneAt(At);
		Out.push_back(float(Trip->Land->PisteAt(At.X / 100., At.Y / 100.))); Out.push_back(FEndlessLand::HasRoad(Z) && Z.Pattern != ELandPattern::Pistes ? 1.f : 0.f);
	}
	*N = int(Out.size()); return Out.data();
}
/** The patterns on a tile's launch humps and then its water: seven numbers for each corner, three corners for each triangle: place, colour, and 1 or how deep the water is as FTripGround::MakeWater says it. */
OUT const float* trip_humps(int X, int Y, int* N)
{
	static std::vector<float> Out; Out.clear();
	if (Trip) { TArray<FVector> P; TArray<FColor> C; FTripGround::MakeHumps(*Trip->Land, FIntPoint(X, Y), P, C); FTripGround::MakeWater(*Trip->Land, FIntPoint(X, Y), P, C); for (int32 i = 0; i < P.Num(); ++i) for (const float V : { float(P[i].X), float(P[i].Y), float(P[i].Z), C[i].R / 255.f, C[i].G / 255.f, C[i].B / 255.f, C[i].A / 255.f }) Out.push_back(V); }
	*N = int(Out.size()); return Out.data();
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

namespace
{
	std::string Quote(const FString& V) { return "\"" + ToUtf8(*Clean(V)) + "\""; }
	std::string Number(double V) { char B[40]; std::snprintf(B, sizeof B, "%.5g", V); return B; }
	std::string Goal(const FTripGoal& G) { return "{\"title\":" + Quote(G.Title) + ",\"what\":" + Quote(G.What) + ",\"opens\":" + Quote(G.Opens) + ",\"now\":" + Number(G.Now) + ",\"need\":" + Number(G.Need) + ",\"done\":" + (G.bDone ? "1" : "0") + ",\"fresh\":" + (G.bNew ? "1" : "0") + "}"; }
}

/** The pages before a trip: cars, drivers, first weapons, challenges and records. They work before one is open. */
OUT const char* trip_book()
{ Awake();
	static std::string Out; const FTripBook& B = FTripBook::Get(); Out = "{"; const auto List = [](const char* Key, const TArray<FTripChoice>& All)
	{
		Out += std::string(Out.size() > 1 ? "," : "") + "\"" + Key + "\":["; bool bFirst = true;
		for (const FTripChoice& C : All) { Out += std::string(bFirst ? "" : ",") + "{\"name\":" + Quote(C.Name.ToString()) + ",\"title\":" + Quote(C.Title) + ",\"what\":" + Quote(C.What) + ",\"how\":" + Quote(C.How) + ",\"now\":" + Number(C.Now) + ",\"need\":" + Number(C.Need) + ",\"open\":" + (C.bOpen ? "1" : "0") + ",\"on\":" + (C.bPicked ? "1" : "0") + "}"; bFirst = false; }
		Out += "]";
	};
	List("cars", B.Cars()); List("drivers", B.Drivers()); List("weapons", B.Weapons());
	Out += ",\"goals\":["; bool bFirst = true; for (const FTripGoal& G : B.Goals()) { Out += (bFirst ? "" : ",") + Goal(G); bFirst = false; }
	Out += "],\"records\":["; bFirst = true; for (const FTripRecord& R : B.Records()) { Out += std::string(bFirst ? "" : ",") + "[" + Quote(R.Title) + "," + Quote(R.Value) + "," + (R.bNew ? "1" : "0") + "]"; bFirst = false; }
	Out += "],\"shop\":["; bFirst = true;
	for (const FTripWare& W : B.Shop()) { Out += std::string(bFirst ? "" : ",") + "{\"key\":" + Quote(W.Key.ToString()) + ",\"kind\":" + Quote(W.Kind.ToString()) + ",\"title\":" + Quote(W.Title) + ",\"what\":" + Quote(W.What) + ",\"level\":" + Number(W.Level) + ",\"most\":" + Number(W.Most) + ",\"price\":" + Number(W.Price) + ",\"can\":" + (W.bCanBuy ? "1" : "0") + "}"; bFirst = false; }
	Out += "],\"money\":" + Number(B.Money()) + ",\"car\":" + Quote(B.Car().ToString()) + "}"; return Out.c_str();
}
OUT int trip_pick(const char* Kind, const char* Name) { Awake(); return FTripBook::Get().Pick(FName(FString(Kind)), FName(FString(Name))); }
/** Buys one thing from the shop, or gives all upgrades back when Key is empty. */
OUT int trip_buy(const char* Key) { Awake(); FTripBook& B = FTripBook::Get(); return Key && *Key ? int(B.Buy(FName(FString(Key)))) : B.Refund(); }
/** What stays between trips, for the browser to keep. What: 1 forgets everything, 2 opens everything. */
OUT const char* trip_keep(const char* Was, int What) { Awake(); static std::string Out; FTripBook& B = FTripBook::Get(); if (What == 1) B.Forget(); else if (What == 2) B.OpenAll(); else if (Was && *Was) B.Read(FString(Was)); Out = ToUtf8(*B.Text()); return Out.c_str(); }

/** The trip as the game keeps it when somebody leaves, to go on with it in Unreal. Saved as RoadTripGoing.json in the profile's folder. */
OUT const char* trip_going() { static std::string Out; Out = Trip ? ToUtf8(*FSafeFile::MakeText(FTripSave::Picture(*Trip))) : std::string(); return Out.c_str(); }

/** Everything that is written on the screen. */
OUT const char* trip_text()
{
	Text = "{"; if (!Trip) return "{}";
	const ARoadTrip& R = *Trip; const FBuggyState& S = R.Buggy->GetState(); const ALootField& Chest = *R.Loot();
	Say("time", R.News.RoundSeconds); Say("level", R.Rank); Say("xp", R.Xp); Say("need", R.Need()); Say("kills", R.News.Kills); Say("alive", R.Surfers->Alive());
	Say("health", R.Health / FMath::Max(R.MaxHealth, 1.f)); Say("boost", S.Boost); Say("boosting", S.bBoosting); Say("kmh", S.Velocity.Size2D() * .036); Say("chain", R.Chain); Say("air", S.GroundedWheels == 0);
	Say("zone", R.ZoneIndex); Say("land", R.Land->AllZones()[R.ZoneIndex].DisplayName); Say("next", R.Forecast); if (!R.StopName.IsEmpty()) { Say("stop", R.StopName); Say("stopMetres", R.StopMetres); Say("stopTurn", R.StopTurn); Say("stopHeld", R.StopHeld / FMath::Max(TripSettings::Hold, .1f)); } Say("bosses", R.BossCount); Say("goal", TripSettings::BossGoal);
	Say("over", R.IsOver()); Say("finish", R.bAtFinish); Say("moves", R.Moves); Say("paused", R.bPauseTrip); Say("won", R.bWonTrip); Say("stopped", (Chest.IsPicking() ? 1 : 0) + (R.bLooting ? 2 : 0) + (FStage::World->IsPaused() ? 4 : 0) + (R.bStopping ? 8 : 0) + 16 * R.Meta.Cards(R).Num() + 256 * int(R.Meta.About())); if (R.NoticeLeft > 0) Say("say", R.Notice);
	if (const FSurfer* B = R.Surfers->Find(R.BossId)) { Say("boss", B->Info->DisplayName); Say("bossHealth", B->Health / B->MaxHealth); }
	{	// hits of the last moment: how long ago, how much of the car it took, and from where, in degrees from the nose, or 999
		std::string L; for (const ARoadTrip::FCarHurt& H : R.Hurts) { const double Ago = R.Surfers->Clock() - H.At; if (Ago < 0 || Ago > ARoadTrip::HurtLasts) continue; const FVector To = H.From - R.Buggy->GetActorLocation(); char B[64]; std::snprintf(B, sizeof B, "%s[%.2f,%.4f,%.0f]", L.empty() ? "" : ",", Ago, H.Share, H.bFrom ? FMath::UnwindDegrees(To.Rotation().Yaw - R.Buggy->GetActorRotation().Yaw) : 999.); L += B; }
		if (!L.empty()) Text += ",\"hits\":[" + L + "]"; Say("healthMax", R.MaxHealth); Say("hitShows", TripSettings::HitShows);
	}
	std::string All;
	const auto Has = [&All](FName Name, const FString& Title, int32 Level, int Kind) { All += (All.empty() ? "[\"" : ",[\"") + ToUtf8(*Name.ToString()) + "\",\"" + ToUtf8(*Clean(Title)) + "\"," + std::to_string(Level) + "," + std::to_string(Kind) + "]"; };
	for (const FCarried& W : R.Weapons->Load.Weapons) Has(W.Name, TripCards::Title(R.Weapons->Load, W.Name), W.Level, 0);
	for (const FCarried& W : R.Weapons->Load.Effects) Has(W.Name, TripCards::Title(R.Weapons->Load, W.Name), W.Level, 1);
	int Kind = 2; for (const TArray<FTripHas>* L : { &R.Meta.Stunted, &R.Meta.Souvenirs, &R.Meta.Rules }) { for (const FTripHas& H : *L) if (const FTripPart* P = TripCards::Find(H.Name)) Has(H.Name, P->Title, H.Count, Kind); ++Kind; }
	Say("circle", R.Meta.Stunts.Circle); Say("snow", R.Meta.Stunts.Snow); Say("hops", R.Meta.Stunts.Hops); Say("shaves", R.Meta.Stunts.ShavesNeeded > 0 ? double(R.Meta.Stunts.Shaves) / R.Meta.Stunts.ShavesNeeded : 0.); Say("harder", R.Meta.DamageNow());
	Say("money", R.Meta.MoneyNow()); Say("purse", FTripBook::Get().Money());
	if (R.Trick.Exists()) { Say("trick", R.Trick.Title()); Say("trickReady", R.Trick.Charge()); Say("tricking", R.Trick.IsOn()); }
	if (const FTripMinute* M = R.Foes.Minute()) Say("theme", M->Title);
	if (!R.bWonTrip && !R.BossId && R.BossCount < TripSettings::BossGoal) Say("bossIn", FMath::Max(R.BossTime(R.BossCount) - R.News.RoundSeconds, 0.f));
	if (R.bWonTrip) { Say("late", R.Foes.Late(R) * 60.f); std::string L; for (const auto& C : R.Foes.Curses) if (C.Value) L += (L.empty() ? "[\"" : ",[\"") + ToUtf8(*C.Key.ToString()) + "\"," + std::to_string(C.Value) + "]"; Text += ",\"curses\":[" + L + "]"; }
	Text += ",\"has\":[" + All + "]";
	if (R.IsOver() || R.bAtFinish || R.bPauseTrip)
	{
		TArray<TPair<FName, float>> Most; for (const auto& D : R.Weapons->Dealt) if (D.Value >= 1.f) Most.Add({ D.Key, D.Value });
		Most.Sort([](const TPair<FName, float>& A, const TPair<FName, float>& B) { return A.Value > B.Value; }); std::string L;
		for (const auto& D : Most) { const FWeaponInfo* I = R.Weapons->Load.Weapon(D.Key); char B[32]; std::snprintf(B, sizeof B, "%.0f", D.Value); L += (L.empty() ? "[\"" : ",[\"") + ToUtf8(*D.Key.ToString()) + "\",\"" + ToUtf8(*Clean(I ? I->DisplayName : D.Key.ToString())) + "\"," + B + "]"; }
		Text += ",\"dealt\":[" + L + "]";
	}
	if (R.IsOver() || R.bAtFinish)
	{
		std::string L; for (const FTripGoal& G : FTripBook::Get().Fresh()) L += (L.empty() ? "" : ",") + Goal(G); Text += ",\"fresh\":[" + L + "]";
		if (FTripGoal G; FTripBook::Get().Closest(G)) Text += ",\"closest\":" + Goal(G);
	}
	// A pick: what the trip's own cards say, and nothing else.
	if (const TArray<FTripCard>& Cards = R.Meta.Cards(R); Chest.IsPicking() && !Cards.IsEmpty())
	{
		Say("picked", R.SelectedCard); Say("cards", R.Meta.Heading()); Say("about", int(R.Meta.About())); Say("all", R.Meta.TakesAll()); Say("rolls", R.Meta.RollsLeft()); Say("throws", R.Meta.ThrowsLeft()); Say("canRoll", R.Meta.CanRoll());
		std::string L; for (int32 i = 0; i < Cards.Num(); ++i)
		{
			const FTripCard& C = Cards[i]; std::string One; const auto Add = [&One](const FString& V) { One += (One.empty() ? "[\"" : ",\"") + ToUtf8(*Clean(V)) + "\""; };
			Add(C.Title); Add(C.What); Add(C.Detail); Add(C.Name.ToString()); Add(C.GoesWith);
			for (const int V : { int(C.Rarity), int(C.Kind), int(C.bEvolves), int(C.bHeld), int(R.Meta.CanThrow(i)), int(C.From) }) One += "," + std::to_string(V);
			L += (L.empty() ? "" : ",") + One + "]";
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
