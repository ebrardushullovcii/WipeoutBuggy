// -HiddenTest: may the graphics card decide by itself what is hidden (F1, "Who skips hidden things"), without a big model vanishing?
//
//   <any map> -game -HiddenTest      exit code 0 when all nine are proven, 1 when something vanished, 2 when a model isn't proven or is missing
//
// Whales, the mothership, a boss in the air: each stands behind a wall that covers all of its box at rest, in the frame of its move that lifts it
// furthest, so only the lifted body shows above the wall. Four pictures of each, next to each other in Saved/HiddenTest: Unreal asks the card, the
// card alone, the card alone with the old box, and the old box again with only the card's check for hidden things switched off. When the model is gone
// in the third and there in the fourth, that check hid it and nothing else did, so the second picture counts. Each model has to prove that for itself.
// docs/move-boxes.md says what the boxes are for and how to read the result.
#include "CoreMinimal.h"

#if !defined(WB_HARNESS) && !UE_BUILD_SHIPPING
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/WorldSettings.h"
#include "HAL/IConsoleManager.h"
#include "ImageUtils.h"
#include "InstancePool.h"
#include "Misc/CommandLine.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "MoveBoxes.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "UnrealClient.h"
#include "UObject/StrongObjectPtr.h"

namespace HiddenTestLocal
{
	/** One model, or two of it. Places is how many its pool starts with in the game: Unreal doesn't check a pool of one. */
	struct FRow
	{
		const TCHAR* Model;
		const TCHAR* Move;
		int32 Frame;
		int32 Count;
		/** How high the top of the lifted body is, in metres. */
		double Top;
		bool bBoss = false;
	};
	static const FRow Rows[] =
	{
		{ TEXT("Whale"), TEXT("Whale_Drop"), 0, 2, 52. },
		{ TEXT("BouncyWhale"), TEXT("Bouncy_Drop"), 0, 2, 52. },
		{ TEXT("Mothership"), TEXT("Mothership_Leave"), 40, 2, 70. },
		{ TEXT("MegaBass"), TEXT("Bass_Drop"), 0, 2, 32. },
		{ TEXT("DinoBoots"), TEXT("Boots_Leave"), 48, 2, 21. },
		{ TEXT("Captain0_0"), TEXT("Entrance"), 0, 2, 23., true },
		{ TEXT("Captain0_0"), TEXT("Entrance"), 0, 1, 23., true },
		{ TEXT("Shark0_0"), TEXT("Entrance"), 32, 2, 17., true },
		{ TEXT("Shark0_0"), TEXT("Entrance"), 32, 1, 17., true },
	};

	/** OldBoxOpen is the control: the same as OldBox, but the card doesn't check what is hidden. */
	enum EShot : int32 { Empty, Asked, CardAlone, OldBox, OldBoxOpen, Shots };
	/** From just above the old box to just below the top of the lifted body. */
	static const double WallHeights[] = { .15, .35, .6 };
	/** The card judges by what it drew in the pictures before, and the smoothing of edges settles over a few. */
	constexpr int32 Settle = 16, Longest = 900;

	static void Set(const TCHAR* Name, int32 Value)
	{
		if (IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(Name)) { Var->ClearFlags(ECVF_SetByMask); Var->Set(Value, ECVF_SetByConsole); }
	}

	/** Where a move starts in the picture of bones. Weapons and bosses keep that in different lists. */
	static int32 StartOf(const FRow& Row)
	{
		FString Text;
		TSharedPtr<FJsonObject> Root;
		if (!FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / (Row.bBoss ? TEXT("Data/crowd.json") : TEXT("Data/props.json")))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root) return -1;
		const TSharedPtr<FJsonObject>* All = nullptr;
		const TSharedPtr<FJsonObject>* Moves = nullptr;
		if (!Root->TryGetObjectField(Row.bBoss ? TEXT("kinds") : TEXT("pieces"), All)) return -1;
		for (const auto& One : (*All)->Values)
		{
			const TSharedPtr<FJsonObject>& Of = One.Value->AsObject();
			bool bThis = FString(*One.Key) == Row.Model;
			const TArray<TSharedPtr<FJsonValue>>* Looks = nullptr;
			if (Row.bBoss && Of->TryGetArrayField(TEXT("looks"), Looks))
				for (const TSharedPtr<FJsonValue>& Look : *Looks) bThis |= FString(Row.Model).StartsWith(Look->AsObject()->GetStringField(TEXT("name")) + TEXT("_"));
			if (!bThis || !Of->TryGetObjectField(TEXT("clips"), Moves)) continue;
			const TSharedPtr<FJsonValue> Move = (*Moves)->TryGetField(Row.Move);
			if (!Move) return -1;
			return int32(Row.bBoss ? Move->AsObject()->GetNumberField(TEXT("start")) : Move->AsArray()[0]->AsNumber());
		}
		return -1;
	}

	class FTest
	{
	public:
		void Tick(UWorld* Now)
		{
			if (bDone || !Now || !Now->IsGameWorld()) return;
			if (World != Now) { World = Now; Waited = 0; }
			APlayerController* Player = Now->GetFirstPlayerController();
			if (!Player || !Player->PlayerCameraManager || ++Waited < 40) return;
			if (!Cam.IsValid() && !Build(*Player)) { Finish(2); return; }
			Now->GetWorldSettings()->SetTimeDilation(.0001f);
			if (Player->GetViewTarget() != Cam.Get()) Player->SetViewTarget(Cam.Get());
			// After a cut the card has nothing to judge by and hides nothing.
			Player->PlayerCameraManager->bGameCameraCutThisFrame = false;
			if (Pictures.IsValidIndex(Shot) && Pictures[Shot].Num()) Next();
			if (bDone) return;
			Show();
			const bool bReady = Shot == Empty || !Pool.Mesh || !Pool.Mesh->IsPSOPrecaching();
			Since = bReady ? Since + 1 : 0;
			if (Since == Settle) FScreenshotRequest::RequestScreenshot(Folder() / TEXT("now.png"), false, false);
			if (++InShot > Longest) { Problem(TEXT("no picture came")); Finish(2); }
		}

	private:
		static FString Folder() { return FPaths::ProjectSavedDir() / TEXT("HiddenTest"); }

		bool Build(APlayerController& Player)
		{
			FActorSpawnParameters Params;
			Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
			// The round moves the view back to the car in every picture, and each change counts as a cut.
			Player.SetActorTickEnabled(false);
			Eye = (Player.GetPawn() ? Player.GetPawn()->GetActorLocation() : FVector::ZeroVector) + FVector(0, 0, 10000);
			Cam = World->SpawnActor<ACameraActor>(Params);
			Wall = World->SpawnActor<AStaticMeshActor>(Params);
			if (!Cam.IsValid() || !Wall.IsValid()) return false;
			Cam->GetCameraComponent()->SetConstraintAspectRatio(false);
			Cam->GetCameraComponent()->SetFieldOfView(40.f);
			Cam->SetActorLocationAndRotation(Eye, FRotator::ZeroRotator);
			Wall->SetMobility(EComponentMobility::Movable);
			Wall->GetStaticMeshComponent()->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")));
			Pictures.SetNum(Shots);
			UGameViewportClient::OnScreenshotCaptured().AddRaw(this, &FTest::Take);
			bBoxes = FMoveBoxes::bOn;
			UE_LOG(LogTemp, Display, TEXT("HiddenTest: %d models behind a wall"), int32(UE_ARRAY_COUNT(Rows)));
			return StartRow();
		}

		bool StartRow()
		{
			const FRow& Row = Rows[At];
			const int32 Start = StartOf(Row);
			Model.Reset(LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Art/%s/%s.%s"), Row.bBoss ? TEXT("Crowd") : TEXT("Props"), Row.Model, Row.Model)));
			Height = 0; Shot = Empty; Since = InShot = 0;
			for (TArray<FColor>& P : Pictures) P.Reset();
			if (!Model || Start < 0) { Problem(TEXT("isn't on this computer")); return false; }
			Frame = float(Start + Row.Frame);
			const FBox Rest = Model->GetBoundingBox();
			Reach = FVector2D(FMath::Max(FMath::Abs(Rest.Min.X), Rest.Max.X), FMath::Max(FMath::Abs(Rest.Min.Y), Rest.Max.Y)).Size();
			Far = FMath::Max(Row.Top * 400., Reach * 4.);
			RestTop = Rest.Max.Z;
			return true;
		}

		void Show()
		{
			const FRow& Row = Rows[At];
			FMoveBoxes::Set(Shot != OldBox && Shot != OldBoxOpen);
			// A new pool for every picture: one that nothing moves in keeps the box it was made with.
			if (InShot == 0)
			{
				if (Pool.Mesh) Pool.Mesh->DestroyComponent();
				Pool = FInstancePool();
				// No shadow: it would still be there without the model.
				Pool.Mesh = FInstancePool::Make(Wall.Get(), Model.Get(), Row.bBoss ? 9 : 4, false, true, Row.bBoss ? 4 : 1);
				Pool.Mesh->SetWorldPositionOffsetDisableDistance(0);
				Pool.Mesh->BoundsScale = 3.f;
			}
			// The eye is as high as the top of the old box and looks straight ahead. The wall ends above it, two thirds of the way to the model.
			// Right in front of the model, or with the view tilted, the card can't tell which of the two is nearer.
			const double Near = (Far - Reach) * .66, Over = (Row.Top * 100. - RestTop) * WallHeights[Height] * Near / Far;
			Wall->SetActorScale3D(FVector(1., 1000., 400.));
			Wall->SetActorLocation(Eye + FVector(Near, 0., Over - 20000.));
			WallTop = Eye + FVector(Near, 0., Over);
			Set(TEXT("r.AllowOcclusionQueries"), Shot == Empty || Shot == Asked);
			Set(TEXT("r.InstanceCulling.OcclusionCull"), Shot == CardAlone || Shot == OldBox);
			Set(TEXT("r.GTSyncType"), Shot != Empty && Shot != Asked);
			const float Boss[9] = { Frame, Frame, 1, Frame, 0, 0, 0, 0, 1 }, Weapon[4] = { Frame, Frame, 1, 0 };
			Pool.Begin();
			for (int32 i = 0; Shot != Empty && i < Row.Count; ++i)
			{
				const FTransform Here(FRotator(0, 90, 0), Eye + FVector(Far, (i - (Row.Count - 1) * .5) * Reach * 1.6, -RestTop));
				Pool.Add(Here, Here, Row.bBoss ? TConstArrayView<float>(Boss) : TConstArrayView<float>(Weapon));
			}
			Pool.End();
		}

		void Take(int32 Wide, int32 High, const TArray<FColor>& Dots)
		{
			if (!Pictures.IsValidIndex(Shot)) return;
			Size = FIntPoint(Wide, High);
			Pictures[Shot] = Dots;
			UE_LOG(LogTemp, Verbose, TEXT("HiddenTest: %s, wall %d, picture %d of %d"), Rows[At].Model, Height, Shot + 1, int32(Shots));
		}

		/** The first row of a picture that shows the wall. Its grain looks different in every picture, so only the sky above it says something about the model. */
		int32 Sky() const
		{
			FVector2D On;
			const APlayerController* Player = World.IsValid() ? World->GetFirstPlayerController() : nullptr;
			if (!Player || !Player->ProjectWorldLocationToScreen(WallTop, On)) return 0;
			return FMath::Clamp(FMath::FloorToInt32(On.Y) - 3, 0, Size.Y);
		}

		/** How many dots of the model a picture has: those above the wall that differ from the picture without it. */
		int32 Seen(EShot Which) const
		{
			const TArray<FColor>& A = Pictures[Empty];
			const TArray<FColor>& B = Pictures[Which];
			const int32 Count = FMath::Min3(A.Num(), B.Num(), Sky() * Size.X);
			int32 Out = 0;
			for (int32 i = 0; i < Count; ++i)
				Out += FMath::Max3(FMath::Abs(A[i].R - B[i].R), FMath::Abs(A[i].G - B[i].G), FMath::Abs(A[i].B - B[i].B)) > 24;
			return Out;
		}

		void Next()
		{
			Since = InShot = 0;
			if (++Shot < Shots) return;
			const FRow& Row = Rows[At];
			const int32 Whole = Seen(Asked), Alone = Seen(CardAlone), Old = Seen(OldBox), Open = Seen(OldBoxOpen), Least = Size.X * Size.Y / 5000;
			const auto Same = [Whole](int32 Dots) { return Dots > Whole * 9 / 10 && Dots < Whole * 11 / 10; };
			const bool bShows = Whole > Least, bGood = Same(Alone), bControl = Same(Open);
			const bool bCatches = bShows && bControl && Old < Whole / 10;
			if (!bCatches && bGood && Height + 1 < int32(UE_ARRAY_COUNT(WallHeights)))
			{
				++Height;
				Shot = Empty;
				for (TArray<FColor>& P : Pictures) P.Reset();
				return;
			}
			Save();
			Lines.Add(FString::Printf(TEXT("%-10s %d x %-12s asked %6d dots, card alone %6d, old box %6d, old box without the check %6d, wall %d, %d_%s_x%d.png"),
				!bShows ? TEXT("NOT SEEN") : !bGood ? TEXT("VANISHES") : bCatches ? TEXT("ok") : !bControl ? TEXT("NO CONTROL") : TEXT("not hidden"),
				Row.Count, Row.Model, Whole, Alone, Old, Open, Height + 1, At + 1, Row.Model, Row.Count));
			UE_LOG(LogTemp, Display, TEXT("HiddenTest: %s"), *Lines.Last());
			bVanished |= bShows && !bGood;
			if (bCatches && bGood) ++Proven;
			if (++At >= int32(UE_ARRAY_COUNT(Rows))) { Finish(bVanished ? 1 : Proven == int32(UE_ARRAY_COUNT(Rows)) ? 0 : 2); return; }
			if (!StartRow()) Finish(2);
		}

		/** The middle of all four, next to each other. */
		void Save() const
		{
			const FRow& Row = Rows[At];
			const int32 Edge = FMath::Min(Size.X, Size.Y), Left = (Size.X - Edge) / 2, Gap = 8, Many = Shots - Asked, Across = Edge * Many + Gap * (Many - 1);
			TArray<FColor> Out;
			Out.Init(FColor::White, Across * Edge);
			for (int32 n = 0; n < Many; ++n)
				for (int32 y = 0; y < Edge; ++y)
					for (int32 x = 0; x < Edge; ++x)
					{
						FColor Dot = Pictures[Asked + n][y * Size.X + Left + x];
						Dot.A = 255;
						Out[y * Across + n * (Edge + Gap) + x] = Dot;
					}
			FImageUtils::SaveImageByExtension(*(Folder() / FString::Printf(TEXT("%d_%s_x%d.png"), At + 1, Row.Model, Row.Count)), FImageView(Out.GetData(), Across, Edge));
		}

		void Problem(const TCHAR* What)
		{
			Lines.Add(FString::Printf(TEXT("%s: %s"), Rows[At].Model, What));
			UE_LOG(LogTemp, Error, TEXT("HiddenTest: %s"), *Lines.Last());
		}

		void Finish(int32 Code)
		{
			bDone = true;
			FMoveBoxes::Set(bBoxes);
			UGameViewportClient::OnScreenshotCaptured().RemoveAll(this);
			const FString Verdict = Code == 1 ? FString(TEXT("SOMETHING VANISHES when the card decides alone")) : Code == 0 ? FString(TEXT("nothing vanishes when the card decides alone, and all nine are proven"))
				: FString::Printf(TEXT("no answer yet: only %d of %d are proven, see each line"), Proven, int32(UE_ARRAY_COUNT(Rows)));
			Lines.Add(Verdict);
			FFileHelper::SaveStringArrayToFile(Lines, *(Folder() / TEXT("result.txt")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
			UE_LOG(LogTemp, Display, TEXT("HiddenTest: %s. Pictures in %s, from left to right: asked, card alone, card alone with the old box, the same without the card's check"), *Verdict, *FPaths::ConvertRelativePathToFull(Folder()));
			// A packed game that closes the usual way always ends with 0. So it ends at once there, everything is written by now.
			if (GLog) GLog->Flush();
			FPlatformMisc::RequestExitWithStatus(IS_MONOLITHIC != 0, uint8(Code));
		}

		TWeakObjectPtr<UWorld> World;
		TWeakObjectPtr<ACameraActor> Cam;
		TWeakObjectPtr<AStaticMeshActor> Wall;
		TStrongObjectPtr<UStaticMesh> Model;
		FInstancePool Pool;
		TArray<TArray<FColor>> Pictures;
		TArray<FString> Lines;
		FIntPoint Size = FIntPoint::ZeroValue;
		FVector Eye = FVector::ZeroVector, WallTop = FVector::ZeroVector;
		double Reach = 0., Far = 0., RestTop = 0.;
		float Frame = 0.f;
		int32 At = 0, Height = 0, Shot = 0, Since = 0, InShot = 0, Waited = 0, Proven = 0;
		bool bDone = false, bBoxes = true, bVanished = false;
	};

	static FDelayedAutoRegisterHelper Start(EDelayedRegisterRunPhase::EndOfEngineInit, []
	{
		if (!FParse::Param(FCommandLine::Get(), TEXT("HiddenTest"))) return;
		static FTest Test;
		// Right after the cameras, so nothing sets a cut again before the picture is drawn.
		FWorldDelegates::OnWorldPostActorTick.AddLambda([](UWorld* World, ELevelTick, float) { Test.Tick(World); });
	});
}
#endif
