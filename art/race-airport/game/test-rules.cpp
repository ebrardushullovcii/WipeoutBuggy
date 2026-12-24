// Runs RacePlaneRules.h without Unreal and prints what it does, for source/plane_code.py.
#include "../../../Game/Source/WipeoutBuggy/RacePlaneRules.h"
#include <cstdio>
#include <cstdlib>
using namespace RacePlane;

// test-rules <steps per second> [head roll go door lift]
int main(int Count, char** Args)
{
	const float Dt = 1.f / float(std::atof(Args[1]));
	FNumbers N;
	float* All[5] = { &N.Head, &N.Roll, &N.Go, &N.Door, &N.Lift };
	for (int i = 2; i < Count && i < 7; ++i) *All[i - 2] = float(std::atof(Args[i]));
	std::printf("fixed %g %g %g %g %g %g %g\n", Call, Length, ParkedAfter, LastTail, Ramp, Hold, Floor);
	std::printf("numbers %g %g %g %g %g\n", N.Head, N.Roll, N.Go, N.Door, N.Lift);
	for (int i = 0; i < Seats; ++i) std::printf("seat %g %g\n", SeatX(i), SeatY(i));
	Boxes([](const FBox& B) { std::printf("box %d %g %g %g %g %g %g %g %g\n", int(B.Part), B.X, B.Y, B.Z, B.HalfX, B.HalfY, B.HalfZ, B.Yaw, B.Pitch); });
	FState S;
	S.Tail = Call + N.Head;
	S.Step(Dt, N); // before the call nothing moves
	S.Rolling = 0.f;
	for (float T = 0.f; T < 90.f; T += Dt) { std::printf("t %g %g %g %g %g %d\n", T, S.Tail, S.Speed, S.High, S.Climb, int(S.IsShut())); S.Step(Dt, N); }
}
