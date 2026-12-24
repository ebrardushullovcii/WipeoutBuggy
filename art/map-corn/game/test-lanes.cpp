// Does CornLanes.h say the same as the simulator? game/test-lanes.mjs starts this. It reads a walking grid and drives, and prints both fields.
#include "CornLanes.h"
#include <chrono>
#include <cstdio>
#include <cstring>

int main(int, char** Arg)
{
	std::vector<uint8_t> B;
	if (FILE* F = std::fopen(Arg[1], "rb")) { std::fseek(F, 0, SEEK_END); B.resize(std::ftell(F)); std::rewind(F); if (std::fread(B.data(), 1, B.size(), F) != B.size()) return 1; std::fclose(F); } else return 1;
	int Head[7]; std::memcpy(Head, B.data() + 4, sizeof Head);
	const int W = Head[1], H = Head[2], N = W * H;
	const auto Height = [&](int i) { int16_t z; std::memcpy(&z, &B[32 + 2 * i], 2); return z / 100.f; };
	const auto ToTank = [&](int i) { uint16_t d; std::memcpy(&d, &B[40 + 3 * N + 2 * i], 2); return d == 65535 ? -1.f : d / 10.f; };
	FCornLanes L; L.Start(W, H, Head[4] / 100.f, Head[5] / 100.f, Height, ToTank);
	float a, b, c, d;
	while (std::scanf("%f %f %f %f", &a, &b, &c, &d) == 4) L.Drive(a, b, c, d);
	const auto Began = std::chrono::steady_clock::now();
	L.Update();
	std::fprintf(stderr, "one update: %.1f ms for %d cells\n", std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - Began).count(), L.W * L.H);
	for (int i = 0; i < L.W * L.H; ++i) std::printf("%g %g\n", L.Direct[i], L.Way.empty() ? FCornLanes::Never : L.Way[i]);
}
