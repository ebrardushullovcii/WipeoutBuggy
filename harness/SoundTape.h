#pragma once
#include <fstream>
#include <string>
#include <vector>
class UWorld;
class ARoundGame;

/** Writes down every sound, loop and layer of music of a round or a trip as the camera would hear them. sound_mix.py makes a WAV of it. */
class FSoundTape
{
public:
	struct FNote { double At; std::string File; float Volume, Pitch; };
	std::vector<FNote> Notes;
	/** From the repository, after FStage::Wake and before the level opens: the table of sounds lies there. */
	explicit FSoundTape(const std::string& Repo);
	~FSoundTape();
	/** After each step of the world. Nothing is written before a file is open. */
	void Step(UWorld* World, float Dt);
	void Open(const std::string& File);
	double Now = 0;
private:
	UWorld* W = nullptr;
	std::ofstream Out;
	size_t Written = 0;
	double NextLook = 0;
};
