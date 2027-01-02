// Draws the overhead game's islands with their heights and measures them. No Unreal needed.
//   shape <folder>          a picture of every island (.ppm) and a line about it: shores, hidden places, steepest road
#include "TideShape.h"
#include "TideDefense.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <string>
using namespace Tide;

int main(int argc, char** argv)
{
	const std::string Out = argc > 1 ? argv[1] : ".";
	const int Only = argc > 2 ? std::atoi(argv[2]) : -1;
	constexpr int W = 760, H = 560; // two board units for each dot
	for (int M = 0; M < Maps; ++M) if (Only < 0 || Only == M)
	{
		Shape S; S.Lay(M);
		Match G; G.Begin(M, 1);
		std::vector<float> Up(W*H);
		const auto Clip = [](float A, float B, float X) { const float T = std::clamp((X-A)/(B-A), 0.f, 1.f); return T*T*(3-2*T); };
		for (int J = 0; J < H; ++J) for (int I = 0; I < W; ++I)
		{
			const Point P{ I*2.f, J*2.f };
			const float In = Inland(M,P)*Shape::Metre, D = G.From(P)*Shape::Metre;
			float Z = S.Land(P)*Clip(-4.2f,-.4f,In);
			bool bOver = false; float Near = 1e9f;
			for (size_t R = 0; R < S.Roads.size(); ++R) for (size_t K = 0; K < S.Climb[R].size(); ++K) if (const float F = Distance(S.Roads[R].At(K/Shape::Metre),P); F < Near) { Near = F; bOver = S.Bridge[R][K] != 0; }
			if (ToPool(M,P) < 0) Z = -2.5f; else if (In < -12) Z = -4;
			if (D < 9.3f && (!bOver || D < 4.5f)) Z = S.Way(P)*(1-Clip(5.5f,9.3f,D)) + Z*Clip(5.5f,9.3f,D);
			Up[J*W+I] = Z;
		}
		const auto At = [&](float X, float Y) { return Up[std::clamp(int(Y/2),0,H-1)*W + std::clamp(int(X/2),0,W-1)]; };
		// What the camera can't see: it looks 40 degrees down, from the lower edge.
		const auto Hidden = [&](Point P, float Tall) { const float Z = At(P.X,P.Y) + Tall; for (float K = 16; K < 420; K += 4) if (At(P.X,P.Y+K) > Z + K*Shape::Metre*.84f) return true; return false; };
		int All = 0, Dark = 0, Open = 0, Lost = 0; float Steep = 0, Top = 0;
		for (size_t R = 0; R < S.Roads.size(); ++R) for (size_t K = 1; K < S.Climb[R].size(); ++K) { ++All; Dark += Hidden(S.Roads[R].At(K/Shape::Metre),.8f); Steep = std::max(Steep,std::abs(S.Climb[R][K]-S.Climb[R][K-1])); Top = std::max(Top,S.Climb[R][K]); }
		std::vector<unsigned char> Dye(W*H*3);
		for (int J = 0; J < H; ++J) for (int I = 0; I < W; ++I)
		{
			const Point P{ I*2.f, J*2.f }; const float Z = Up[J*W+I];
			const float DX = (Up[J*W+std::min(I+1,W-1)] - Up[J*W+std::max(I-1,0)])/.48f, DY = (Up[std::min(J+1,H-1)*W+I] - Up[std::max(J-1,0)*W+I])/.48f;
			const float Lit = std::clamp((.75f*DX + .35f*DY + .9f)/std::sqrt(1+DX*DX+DY*DY)*.95f, .12f, 1.15f);
			const bool bRoad = G.From(P) < 36, bClear = G.Ground(P) == Site::Clear, bHid = Hidden(P,1.5f);
			if (bClear && !(I%4) && !(J%4)) { ++Open; Lost += bHid; }
			const Look& L = Islands[M].Paint;
			unsigned C = Z < -1 ? L.Sea : bRoad ? L.Dirt : Inland(M,P) < 0 ? L.Sand : L.Lawn;
			float K = Z < -1 ? 1.f : Lit*(.75f + Z/90); if (bClear && !bRoad) K *= 1.12f; if (bHid && Z > -1) K *= .45f;
			for (int Q = 0; Q < 3; ++Q) Dye[size_t((J*W+I)*3+Q)] = (unsigned char)std::clamp(float((C >> (16-8*Q)) & 255)*K, 0.f, 255.f);
			if (Z > 0 && int(Z/3) != int(Up[std::min(J+1,H-1)*W+I]/3)) for (int Q = 0; Q < 3; ++Q) Dye[size_t((J*W+I)*3+Q)] /= 2;
		}
		for (const auto& Q : Islands[M].Squares) for (int Y = -7; Y <= 7; ++Y) for (int X = -7; X <= 7; ++X) { unsigned char* D = &Dye[size_t(((int(Q.At.Y/2)+Y)*W + int(Q.At.X/2)+X)*3)]; D[0] = 255; D[1] = (unsigned char)(40*Q.Kind); D[2] = 255; }
		if (FILE* F = std::fopen((Out + "/" + std::to_string(M) + ".ppm").c_str(),"wb")) { std::fprintf(F,"P6 %d %d 255\n",W,H); std::fwrite(Dye.data(),1,Dye.size(),F); std::fclose(F); }
		std::printf("%-16s top %4.1f  steepest %.2f  road hidden %4.1f%%  places hidden %4.1f%%  starts",Islands[M].Name,Top,Steep,Dark*100.f/All,Lost*100.f/std::max(Open,1));
		for (const Trail& R : S.Roads) std::printf(" %.0f",Inland(M,R.Nodes.front()));
		float Gap = 1e9f;
		for (const auto& Q : Islands[M].Squares) { if (const Site Is = G.Ground(Q.At); Is != Site::Clear && Is != Site::Loose) std::printf("  square %.0f %.0f is taken",Q.At.X,Q.At.Y); for (const auto& O : Islands[M].Squares) if (&O != &Q) Gap = std::min(Gap,Distance(O.At,Q.At)); }
		std::printf("  squares %d, closest %.0f\n",int(Islands[M].Squares.size()),Gap);
	}
}
