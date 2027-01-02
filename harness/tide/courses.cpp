// Draws the race courses of every island and says what they are like. No Unreal needed.
//   courses <folder> [island]     one picture (.ppm) for each island
#include "TideRace.h"
#include "TideDefense.h"
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <string>
using namespace Tide;

int main(int argc, char** argv)
{
	const std::string Out = argc > 1 ? argv[1] : ".";
	const int Only = argc > 2 ? std::atoi(argv[2]) : -1;
	for (int M = 0; M < Maps; ++M) if (Only < 0 || M == Only)
	{
		const auto T0 = std::chrono::steady_clock::now();
		const Terrain& T = TerrainOn(M);
		const auto T1 = std::chrono::steady_clock::now();
		const auto& All = CoursesOn(M);
		const auto T2 = std::chrono::steady_clock::now();
		const auto Ms = [](auto A, auto B) { return std::chrono::duration<double,std::milli>(B-A).count(); };
		if (getenv("N")) {} std::printf("%-16s ground %.0f ms, courses %.0f ms\n",Islands[M].Name,Ms(T0,T1),Ms(T1,T2));
		constexpr int W = 740, H = 540;
		std::vector<unsigned char> Dye(size_t(W*H*3)*CoursesEach);
		for (int K = 0; K < CoursesEach; ++K)
		{
			const auto Dot = [&](Point P, int R, unsigned C) { for (int Y = -R; Y <= R; ++Y) for (int X = -R; X <= R; ++X) { const int A = int(P.X/2)+X, B = int(P.Y/2)+Y; if (A < 0 || B < 0 || A >= W || B >= H) continue; unsigned char* D = &Dye[size_t((B*W*CoursesEach+K*W+A)*3)]; D[0] = (unsigned char)(C>>16); D[1] = (unsigned char)(C>>8); D[2] = (unsigned char)C; } };
			for (int J = 0; J < H; ++J) for (int I = 0; I < W; ++I)
			{
				const Point P{ I*2.f,J*2.f }; const int C = Terrain::Of(P);
				const float Z = T.At(P), L = std::clamp(.8f+(T.At(P-Point{ 10,10 })-T.At(P+Point{ 10,10 }))*-.1f,.35f,1.2f)*(.7f+Z/80);
				unsigned X = T.Road[size_t(C)] ? 0xd9a060 : T.Open[size_t(C)] ? 0x90c070 : Z < -1 ? 0x2080a0 : 0x8a7060;
				unsigned V = 0; for (int Q = 0; Q < 3; ++Q) V |= unsigned(std::clamp(float((X>>(16-8*Q))&255)*L,0.f,255.f)) << (16-8*Q);
				Dot(P,0,V);
			}
			if (K >= int(All.size())) continue;
			const Course& C = All[size_t(K)];
			for (const Point& P : C.Line) Dot(P,1,0xffffff);
			for (size_t G = 0; G < C.Gates.size(); ++G)
			{
				const Gate& X = C.Gates[G];
				for (float S = 0; S <= 1; S += .05f) Dot(X.Post(0)+(X.Post(1)-X.Post(0))*S,1,G == 0 ? 0x00ff40 : G+1 == C.Gates.size() ? 0xff2020 : 0xffe000);
				for (int S = 0; S < 10; ++S) Dot(X.At+X.Ahead()*float(S*4),1,0xff00ff);
			}
			std::printf("   %-20s gates %2d  length %4.0f (%3.0f m)  off road %2.0f%%  climb %3.0f m  jumps %d  beach %d\n",C.Name,int(C.Gates.size()),C.Length,C.Length*.12f,C.Off*100/std::max(C.Length,1.f),C.Climb,C.Jumps,int(std::count_if(C.Gates.begin(),C.Gates.end(),[](const Gate& X) { return X.Way < 0; })));
		}
		if (FILE* F = std::fopen((Out+"/c"+std::to_string(M)+".ppm").c_str(),"wb")) { std::fprintf(F,"P6 %d %d 255\n",W*CoursesEach,H); std::fwrite(Dye.data(),1,Dye.size(),F); std::fclose(F); }
	}
}
