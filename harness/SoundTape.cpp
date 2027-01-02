// See SoundTape.h.
#include "SoundTape.h"
#include "Stage.h"
#include "MapMusic.h"
#include "RoundGame.h"
#include "SoundBoard.h"
#include "Camera/PlayerCameraManager.h"
#include "EngineUtils.h"
#include <cstdio>
#include <sstream>

extern bool bSoundsThere_;

FSoundTape::FSoundTape(const std::string& Repo)
{
	bSoundsThere_ = true;
	// In the game an import script copies it.
	std::ifstream In(Repo + "/art/sound/sounds.csv"); std::stringstream All; All << In.rdbuf();
	FHarnessFiles::Put(FHarnessFiles::Project + "Content/Data/sounds.csv", All.str());
	USoundBoard::Heard = [this](const FString& File, const FVector* At, float Volume, float Pitch)
	{
		// As far away as it is for the camera: whole up to 15 metres, and 60 dB less 105 metres further on, as USoundBoard::Open says.
		if (At && W) if (const APlayerController* PC = W->GetFirstPlayerController()) if (PC->PlayerCameraManager)
			Volume *= FMath::Pow(10.f, -3.f * float(FMath::Clamp((FVector::Dist(*At, PC->PlayerCameraManager->GetCameraLocation()) - 1500.) / 10500., 0., 1.)));
		Notes.push_back({ Now, TCHAR_TO_UTF8(*File), Volume, Pitch });
	};
}

FSoundTape::~FSoundTape() { USoundBoard::Heard = nullptr; }

void FSoundTape::Open(const std::string& File) { Out.open(File); Notes.clear(); Written = 0; Now = NextLook = 0; }

void FSoundTape::Step(UWorld* World, float Dt)
{
	W = World; Now += Dt;
	if (!Out.is_open()) return;
	char Line[300];
	for (; Written < Notes.size(); ++Written) { const FNote& N = Notes[Written]; std::snprintf(Line, sizeof Line, "N %.3f %s %.4f %.4f\n", N.At, N.File.c_str(), N.Volume, N.Pitch); Out << Line; }
	if (Now < NextLook) return;
	NextLook += .1;
	ARoundGame* Round = nullptr; for (TActorIterator<ARoundGame> It(W); It && !Round; ++It) Round = *It;
	USoundBoard* Board = Round ? Round->GetSounds() : nullptr; if (!Board) return;
	std::snprintf(Line, sizeof Line, "B %.2f", Now); Out << Line;
	// Without a speaker no loop is ever taken off, so songs and places from before don't count.
	const auto Plays = [&](FName Name)
	{
		if (FMapMusic::AllSurroundings().Contains(Name)) return Name == FMapMusic::Surroundings(Board->PlaceName());
		if (!Name.ToString().StartsWith(TEXT("music")) || Name == Round->CalmTune()) return true;
		for (int i = 0; i < FMapMusic::Layers; ++i) if (Name == FMapMusic::Layer(Board->Piece, i)) return true;
		return false;
	};
	for (const auto& S : Board->All) if (S.Value.bLoop && S.Value.Level > .002f && Plays(S.Key)) { std::snprintf(Line, sizeof Line, " %s=%.3f", TCHAR_TO_UTF8(*S.Key.ToString()), S.Value.Level); Out << Line; }
	Out << "\n";
}
