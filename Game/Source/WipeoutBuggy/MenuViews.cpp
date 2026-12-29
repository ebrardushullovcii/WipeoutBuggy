// -MenuTest=views: the driving camera from several distances, to choose between them by looking. Each car stands in front of a crowd with six big weapons on it,
// and every view is a picture of the same moment. The last one of each car looks behind.
//   -ViewCars=Buggy+MonsterTruck+StretchLimo   -Views=8.4:4.7+9.4:5.2+10.4:5.8 (metres for the buggy; the other cars keep their share)   -ViewLevel=5, 0 is a car without weapons
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "BuggyTuning.h"
#include "Crowd.h"
#include "MenuScreens.h"
#include "MenuTest.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "RoadMap.h"
#include "RoundClock.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "SeeCar.h"

void AMenuTest::FillViews()
{
	FString Cars = TEXT("Buggy"), Views = TEXT("8.4:4.7+9.4:5.2+10.4:5.8");
	int32 Level = 5;
	FParse::Value(FCommandLine::Get(), TEXT("ViewCars="), Cars);
	FParse::Value(FCommandLine::Get(), TEXT("Views="), Views);
	FParse::Value(FCommandLine::Get(), TEXT("ViewLevel="), Level);
	TArray<FString> Each, Names;
	Cars.ParseIntoArray(Names, TEXT("+")); Views.ParseIntoArray(Each, TEXT("+"));
	// The way a player sees it when the crowd comes up the road, and with as many again behind the car.
	const auto Place = [this]
	{
		const FRoad& R = Round->Map().Roads[0]; const float From = R.Length() * .55f;
		const FVector2f P = R.At(From), F = R.Forward(From);
		RoundClock::SendHome(*Round->Crowd());
		Round->Car()->bAutoDrive = true; Round->Car()->AutoInput = FBuggyInput();
		Round->Car()->PlaceAt(FVector(P.X, P.Y, Round->Crowd()->GroundHere(P) + 90.f), FVector(-F.X, -F.Y, 0));
		for (int32 i = 0; i < 60; ++i) Round->Crowd()->Spawn("Surfer", 0, From - 22.f - i / 6 * 2.f, (i % 6 - 2.5f) * 130.f, 30.f, 0.f);
		for (int32 i = 0; i < 24; ++i) Round->Crowd()->Spawn("Surfer", 0, From + 9.f + i / 4 * 2.5f, (i % 4 - 1.5f) * 160.f, 30.f, 0.f);
	};
	Stops = {
		{ TEXT("start"), 1.5f, [this] { Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
		{ TEXT("wave"), .5f, [this] { Round->bEndlessHealth = true; Round->StartWave(); Round->SkipQueue(); }, nullptr, false } };
	for (const FString& Whose : Names)
	{
		const FName Car(*Whose);
		Stops.Add({ Whose + TEXT("_ready"), 1.6f, [this, Car, Level, Place]
		{
			if (Round->Car()->Model().Name != Car) Round->Car()->DriveThis(Car);
			Round->Arms()->Load.Clear();
			if (Level > 0) for (const FName W : { FName("SharkPack"), FName("BeachBall"), FName("RubberDuckArmy"), FName("LightningLink"), FName("CoconutMortar"), FName("BubbleBlower") }) Round->Arms()->Load.Give(W, Level);
			Round->Arms()->Refresh();
			Place();
		}, nullptr, false });
		for (const FString& One : Each)
		{
			FString Far, High;
			if (!One.Split(TEXT(":"), &Far, &High)) continue;
			Stops.Add({ Whose + TEXT("_") + Far.Replace(TEXT("."), TEXT("-")), .25f, [Far, High]
			{
				FDriveCamera::TestFar = FCString::Atof(*Far) / UBuggyTuning::Plain().CamDistance;
				FDriveCamera::TestHigh = FCString::Atof(*High) / UBuggyTuning::Plain().CamHeight;
			}, [this, Car] { return Round->Car()->Model().Name == Car; } });
		}
		Stops.Add({ Whose + TEXT("_behind"), .3f, [] { FDriveCamera::bHoldBehind = true; }, [this] { return Round->Car()->View.IsBehind(); } });
		Stops.Add({ Whose + TEXT("_over"), .1f, [] { FDriveCamera::bHoldBehind = false; FDriveCamera::TestFar = FDriveCamera::TestHigh = 1.f; }, [this] { return !Round->Car()->View.IsBehind(); }, false });
	}
}

/**
 * -MenuTest=crowded: a hundred surfers all around the car, with the rule that keeps the car in the picture and without it, and looking behind. -Around=100 -ViewCars=Buggy+Motorcycle+StretchLimo
 */
void AMenuTest::FillCrowded()
{
	FString Cars = TEXT("Buggy+Motorcycle");
	int32 Around = 100;
	FParse::Value(FCommandLine::Get(), TEXT("ViewCars="), Cars);
	FParse::Value(FCommandLine::Get(), TEXT("Around="), Around);
	TArray<FString> Each;
	Cars.ParseIntoArray(Each, TEXT("+"));
	const auto Place = [this, Around]
	{
		const FRoad& R = Round->Map().Roads[0]; const float From = R.Length() * .55f;
		const FVector2f P = R.At(From), F = R.Forward(From);
		RoundClock::SendHome(*Round->Crowd());
		Round->Car()->bAutoDrive = true; Round->Car()->AutoInput = FBuggyInput();
		Round->Car()->PlaceAt(FVector(P.X, P.Y, Round->Crowd()->GroundHere(P) + 90.f), FVector(-F.X, -F.Y, 0));
		// Rows of ten across the road, from ten metres ahead of the car to nine behind it, with room for the car itself. Every second row holds up noodles.
		for (int32 i = 0, Row = 0; i < Around; ++Row)
		{
			const float Along = -10.f + Row * 19.f / FMath::Max(Around / 10 - 1, 1);
			for (int32 k = 0; k < 10 && i < Around; ++k, ++i)
			{
				const float Side = (k - 4.5f) * 105.f;
				if (FMath::Abs(Along) < 2.6f && FMath::Abs(Side) < 190.f) continue;
				Round->Crowd()->Spawn(Row % 2 ? "SurferNoodles" : "Surfer", 0, From + Along, Side, 30.f, 0.f);
			}
		}
	};
	const auto Shown = [this] { UE_LOG(LogTemp, Display, TEXT("MENU: %d surfers in the way, the camera has lifted by %.0f%%"), FSeeCar::Now, Round->Car()->View.LiftedForCrowd() * 100.f); };
	Stops = {
		{ TEXT("start"), 1.5f, [this] { Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
		{ TEXT("wave"), .5f, [this] { Round->bEndlessHealth = true; Round->StartWave(); Round->SkipQueue(); }, nullptr, false } };
	for (const FString& Whose : Each)
	{
		const FName Car(*Whose);
		Stops.Append(TArray<FStop>{
			{ Whose + TEXT("_before"), 1.3f, [this, Car, Place] { if (Round->Car()->Model().Name != Car) Round->Car()->DriveThis(Car); Round->Arms()->Load.Clear(); Round->Arms()->Refresh(); FSeeCar::bOn = false; Place(); }, [] { return FSeeCar::Now == 0; } },
			{ Whose + TEXT("_after"), 1.3f, [Place] { FSeeCar::bOn = true; Place(); }, [Shown] { Shown(); return FSeeCar::Now > 0; } },
			{ Whose + TEXT("_behind"), .6f, [] { FDriveCamera::bHoldBehind = true; }, [Shown, this] { Shown(); return Round->Car()->View.IsBehind(); } },
			{ Whose + TEXT("_over"), .2f, [] { FDriveCamera::bHoldBehind = false; }, nullptr, false } });
	}
}

/**
 * -MenuTest=bossway: a boss between the camera and the car, as he was on 28 December (dots) and as the camera makes way for him: farther off, close, at the bumper, and looking behind.
 * Then he moves by himself, and the car keeps crossing close to him. That measures how long he really hides it.
 * -WayBosses=SurfVan+BoardGiant+SurferKing   -WayAlone: only the part where he moves by himself   -WayLog: one line for every picture
 */
void AMenuTest::FillBossWay()
{
	FString Bosses = TEXT("SurfVan+BoardGiant+SurferKing");
	FParse::Value(FCommandLine::Get(), TEXT("WayBosses="), Bosses);
	TArray<FString> Each;
	Bosses.ParseIntoArray(Each, TEXT("+"));
	const TSharedRef<float> Gap = MakeShared<float>(6.f);
	const bool bAlone = FParse::Param(FCommandLine::Get(), TEXT("WayAlone"));
	// He would walk off or ram, so he is put back in every picture: this many metres of air behind the car, across the road like somebody who has just turned.
	const auto Hold = [this, Gap]
	{
		const ABuggyPawn* Car = Round->Car();
		for (const int32 i : Round->Crowd()->BossIndices())
		{
			if (!Round->Crowd()->Surfers.IsValidIndex(i)) continue;
			FSurfer& S = Round->Crowd()->Surfers[i];
			const FSeeCar::FBody Body = FSeeCar::BodyOf(S);
			const FVector Back = -Car->GetActorForwardVector().GetSafeNormal2D(), At = Car->GetActorLocation() + Back * (*Gap * 100.f + Body.Wide + 160.f);
			S.Pos = S.Was = FVector(At.X, At.Y, Round->Crowd()->GroundHere(FVector2f(At.X, At.Y)));
			S.Yaw = float(Back.Rotation().Yaw) + 90.f;
		}
	};
	// The car on its spot, and the boss once: he needs seconds to arrive, and only afterwards he is as big as he is.
	const auto Place = [this, Gap](FName Who, float Metres, bool bOver)
	{
		*Gap = Metres; FSeeCar::bOverBoss = bOver; FDriveCamera::bHoldBehind = false;
		const FRoad& R = Round->Map().Roads[0]; const float From = R.Length() * .55f;
		const FVector2f P = R.At(From), F = R.Forward(From);
		Round->Car()->bAutoDrive = true; Round->Car()->AutoInput = FBuggyInput();
		Round->Car()->PlaceAt(FVector(P.X, P.Y, Round->Crowd()->GroundHere(P) + 90.f), FVector(-F.X, -F.Y, 0));
		const TArray<int32>& There = Round->Crowd()->BossIndices();
		if (There.ContainsByPredicate([this, Who](int32 i) { return Round->Crowd()->Surfers.IsValidIndex(i) && !Round->Crowd()->Surfers[i].bDead && Round->Crowd()->Surfers[i].Info->Name == Who; })) return;
		RoundClock::SendHome(*Round->Crowd());
		Round->Crowd()->Spawn(Who, 0, From + 8.f, 0.f, 30.f, 0.f);
	};
	// The car in the picture, and nobody half there.
	const auto Clear = [this]
	{
		const ABuggyPawn* Car = Round->Car();
		bool bGood = true;
		for (const int32 i : Round->Crowd()->BossIndices())
		{
			const FSurfer& S = Round->Crowd()->Surfers[i];
			const float Free = FSeeCar::FreeOf(FSeeCar::BodyOf(S), Car->GetActorLocation() + FVector(0, 0, 90), Car->CameraSpot(), 0.f);
			UE_LOG(LogTemp, Display, TEXT("MENU: %s, %.0f%% of the way to the camera is free, he is drawn at %.2f, the camera has risen %.0f degrees"), *S.Info->Name.ToString(), Free * 100.f, S.ViewSize, Car->View.Lifted());
			// Whoever is behind the lens isn't drawn at all, and nobody updates how much of him is seen.
			const bool bBehindLens = ((S.Pos - Car->CameraSpot()) | Car->CameraPlace().GetUnitAxis(EAxis::X)) < 150.;
			bGood &= (Free >= 1.f && S.ViewSize == 1.f) || S.ViewSize == 0.f || bBehindLens;
			// The road ahead stays in the picture: the lens never looks down much steeper than the usual view.
			const double Down = -Car->CameraPlace().Rotator().Pitch;
			UE_LOG(LogTemp, Display, TEXT("MENU: it looks %.0f degrees down and stands %.0f aside"), Down, Car->View.BossAside());
			bGood &= Down < 36.;
		}
		return bGood;
	};
	Stops = {
		{ TEXT("start"), 1.5f, [this] { Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
		{ TEXT("wave"), .5f, [this, Hold] { Round->bEndlessHealth = true; Round->StartWave(); Round->SkipQueue(); Always = Hold; }, nullptr, false } };
	for (const FString& Whose : Each)
	{
		const FName Who(*Whose);
		Stops.Add({ Whose + TEXT("_arrives"), 8.f, [Place, Who] { Place(Who, 12.f, true); }, [this, Who]
		{
			for (const int32 i : Round->Crowd()->BossIndices()) if (const FSurfer& S = Round->Crowd()->Surfers[i]; S.Info->Name == Who) return S.Boss.Act != EBossAct::Arrive && !Round->IsOver();
			return false;
		}, false });
		for (const float Metres : { 5.f, 2.f, .3f })
		{
			const FString Named = Whose + FString::Printf(TEXT("_%.0fdm"), Metres * 10.f);
			Stops.Add({ Named + TEXT("_before"), 1.8f, [Place, Who, Metres] { Place(Who, Metres, false); }, nullptr });
			Stops.Add({ Named + TEXT("_now"), 2.2f, [Place, Who, Metres] { Place(Who, Metres, true); }, Clear });
		}
		Stops.Add({ Whose + TEXT("_behind"), .8f, [Gap] { *Gap = 5.f; FDriveCamera::bHoldBehind = true; }, nullptr });
		// He comes up from behind, stays on the bumper, falls back and comes again, while the car drives. The view must not swing.
		// Measured over a tenth of a second, as an eye sees it: one short picture after a long one is no swing. And not where the car itself is put back or thrown, because there the view has to follow.
		struct FSeen { double At; FQuat View; };
		struct FTurns { TArray<FSeen> Last; FVector Car = FVector::ZeroVector; double Speed = 0., Calm = 2.; int32 Left = 0; };
		const TSharedRef<FTurns> Turns = MakeShared<FTurns>();
		const TSharedRef<double> Fastest = MakeShared<double>(0.), Clock = MakeShared<double>(-1.);
		Stops.Add({ Whose + TEXT("_drive"), .1f, [this, Hold, Gap, Turns, Fastest, Clock, Place, Who]
		{
			Place(Who, 12.f, true); *Fastest = 0.; *Clock = -1.; *Turns = FTurns();
			Always = [this, Hold, Gap, Turns, Fastest, Clock]
			{
				const float Dt = GetWorld()->GetDeltaSeconds();
				*Clock += Dt;
				*Gap = 5.75f + 5.25f * FMath::Cos(float(FMath::Max(*Clock, 0.)) * 2.f * PI / 7.f);
				Round->Car()->AutoInput = FBuggyInput(); Round->Car()->AutoInput.Throttle = Round->Car()->GetState().Velocity.Size() < 600.f ? .5f : 0.f;
				Hold();
				const FQuat View = Round->Car()->CameraPlace().GetRotation();
				const FVector At = Round->Car()->GetActorLocation(); const double Speed = Round->Car()->GetState().Velocity.Size();
				FTurns& T = *Turns;
				if (FVector::Dist(At, T.Car) > FMath::Max(300., 3. * Speed * Dt) || FMath::Abs(Speed - T.Speed) > 200.) { T.Calm = FMath::Max(T.Calm, *Clock + 1.5); T.Last.Reset(); ++T.Left; }
				T.Car = At; T.Speed = Speed;
				T.Last.Add({ *Clock, View });
				while (T.Last.Num() > 2 && *Clock - T.Last[1].At >= .1) T.Last.RemoveAt(0);
				if (const double Took = *Clock - T.Last[0].At; *Clock > T.Calm && Took >= .1) *Fastest = FMath::Max(*Fastest, FMath::RadiansToDegrees(View.AngularDistance(T.Last[0].View)) / Took);
			};
		}, nullptr, false });
		for (int32 i = 1; i <= 14; ++i) Stops.Add({ Whose + FString::Printf(TEXT("_drive_%02d"), i), 1.f, nullptr, nullptr });
		Stops.Add({ Whose + TEXT("_calm"), .1f, [this, Hold, Fastest, Turns] { UE_LOG(LogTemp, Display, TEXT("MENU: the view turned by %.0f degrees a second at most, the car was put back or thrown %d times"), *Fastest, FMath::Max(Turns->Left - 1, 0)); Always = Hold; }, [Fastest] { return *Fastest < 75.; }, false });
		Stops.Add({ Whose + TEXT("_behind"), .8f, [Gap] { *Gap = 5.f; FDriveCamera::bHoldBehind = true; }, nullptr });
		if (bAlone) Stops.RemoveAll([Whose](const FStop& S) { return S.Name.StartsWith(Whose) && !S.Name.EndsWith(TEXT("_arrives")); });
		// He walks, drives and attacks as he does in a round. The car crosses close to him again and again and turns back sharply, so he gets between it and the camera from every side.
		struct FHides { double Clock = 0., Now[2] = {}, Longest[2] = {}, All[2] = {}, Gone = 0.; int32 Goal = 0; };
		const TSharedRef<FHides> Hides = MakeShared<FHides>();
		Stops.Add({ Whose + TEXT("_alone"), .1f, [this, Hides, Place, Who]
		{
			Place(Who, 12.f, true); *Hides = FHides();
			Always = [this, Hides, Who]
			{
				FHides& H = *Hides;
				ABuggyPawn* Car = Round->Car();
				const float Dt = GetWorld()->GetDeltaSeconds();
				H.Clock += Dt;
				for (const int32 i : Round->Crowd()->BossIndices())
				{
					const FSurfer& S = Round->Crowd()->Surfers[i];
					if (S.Info->Name != Who || S.bDead) continue;
					const FVector At = Car->GetActorLocation(), Lens = Car->CameraSpot();
					const auto Goal = [&] { const float A = H.Goal * 2.44f; return S.Pos + FVector(FMath::Cos(A), FMath::Sin(A), 0.) * 1500.; };
					if (FVector::Dist2D(At, Goal()) < 500.) ++H.Goal;
					FBuggyInput In; In.Throttle = Car->GetState().Velocity.Size() < 1500. ? .8f : 0.f;
					In.Steer = FMath::Clamp(FMath::FindDeltaAngleDegrees(float(Car->GetActorRotation().Yaw), float((Goal() - At).Rotation().Yaw)) / 30.f, -1.f, 1.f);
					Car->bAutoDrive = true; Car->AutoInput = In;
					// Six points on the car: with four of them behind him it counts as hidden. Once with the body the camera knows, once with the whole box of his model, and the truth lies between them.
					const FTransform Hull = Car->Drawn();
					const FVector Half(Car->Model().Hull.X * .8, Car->Model().Hull.Y * .8, 40.);
					bool bCovers[2];
					for (int32 k = 0; k < 2; ++k)
					{
						const FSeeCar::FBody Body = FSeeCar::BodyOf(S, k ? 1.f : FSeeCar::BodyShare);
						int32 Covered = 0;
						for (const FVector& P : { FVector(1, 1, 0), FVector(1, -1, 0), FVector(-1, 1, 0), FVector(-1, -1, 0), FVector(0, 0, 0), FVector(0, 0, 2) }) Covered += FSeeCar::FreeOf(Body, Lens, Hull.TransformPosition(P * Half), 0.f) < 1.f;
						bCovers[k] = Covered >= 4 && S.ViewSize > .5f;
						H.Now[k] = bCovers[k] ? H.Now[k] + Dt : 0.;
						H.All[k] += bCovers[k] ? Dt : 0.f; H.Longest[k] = FMath::Max(H.Longest[k], H.Now[k]);
					}
					H.Gone += S.ViewSize <= .5f ? Dt : 0.f;
					static const bool bLog = FParse::Param(FCommandLine::Get(), TEXT("WayLog"));
					if (bLog) UE_LOG(LogTemp, Display, TEXT("ALONE,%s,%.3f,%.1f,%d,%d,%.2f,%.1f,%.1f,%.2f,%d"), *Who.ToString(), H.Clock, FVector::Dist2D(At, S.Pos) / 100., bCovers[0], bCovers[1], S.ViewSize, Car->View.BossRisen(), Car->View.BossAside(), Car->View.BossRoom(), int32(S.Boss.Act));
				}
			};
		}, nullptr, false });
		for (int32 i = 1; i <= 20; ++i) Stops.Add({ Whose + FString::Printf(TEXT("_alone_%02d"), i), 1.f, nullptr, nullptr });
		Stops.Add({ Whose + TEXT("_seen"), .1f, [this, Hides, Hold]
		{
			const FHides& H = *Hides;
			UE_LOG(LogTemp, Display, TEXT("MENU: in %.1f s he hid the car for %.2f s at a time at most and %.1f s in all, by the whole box of his model %.2f and %.1f s, and he wasn't drawn for %.1f s"), H.Clock, H.Longest[0], H.All[0], H.Longest[1], H.All[1], H.Gone);
			Always = Hold; Round->Car()->AutoInput = FBuggyInput();
		}, [Hides] { return Hides->Longest[0] < 1.; }, false });
	}
}
