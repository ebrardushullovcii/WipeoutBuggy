#pragma once
// Finds the circles a car draws in the corn and says how round they are. Plain C++ without Unreal, so art/map-corn/game/test-circle.cpp can check it. Metres, on any two axes.
#include <algorithm>
#include <cmath>
#include <vector>

/** One circle that somebody has just closed. */
struct FCropLoop
{
	float X = 0.f, Y = 0.f;
	/** From the middle to the rim. */
	float Radius = 0.f;
	/** 1 to 10. */
	int Score = 0;
	/** Along the rim, about every metre. */
	std::vector<std::pair<float, float>> Rim;
};

class FCropCircle
{
public:
	/** F1: how many metres across it may be, how perfect it has to be (1 is not very, 3 is strict), and which share of its rim has to be corn. */
	float Least = 20.f, Most = 50.f, Strict = 1.f, Corn = .6f;

	void Clear() { Trail.clear(); Before = 1e9f; }

	/** The car is here, on its wheels. True when that closed a circle, and then the trail starts again. */
	bool Drive(float X, float Y, bool bCorn, FCropLoop& Out)
	{
		float Far = 0.f;
		if (!Trail.empty())
		{
			const FSpot& L = Trail.back();
			const float Gone = std::hypot(X - L.X, Y - L.Y);
			if (Gone > Jump) { Clear(); }
			else if (Gone < 1.f) return false;
			else Far = L.Far + Gone;
		}
		Trail.push_back({ X, Y, Far, bCorn });
		// Longer than the way around the biggest circle, drawn badly, never counts.
		size_t Old = 0;
		while (Old < Trail.size() && Far - Trail[Old].Far > Pi * Most * 1.4f) ++Old;
		if (Old > 64) { Trail.erase(Trail.begin(), Trail.begin() + Old); Old = 0; }

		int Close = -1; float Best = Meet;
		for (size_t i = Old; i < Trail.size() && Far - Trail[i].Far > Pi * Least * .8f; ++i)
			if (const float D = std::hypot(X - Trail[i].X, Y - Trail[i].Y); D < Best) { Best = D; Close = (int)i; }
		// Wait until it doesn't get any closer, so the last few metres count too.
		if (Close < 0) { Before = 1e9f; return false; }
		if (Best > 1.f && Best < Before) { Before = Best; return false; }
		Before = 1e9f;
		if (!Judge(Close, Best, Out)) return false;
		Clear();
		return true;
	}

private:
	struct FSpot { float X, Y, Far; bool bCorn; };
	static constexpr float Pi = 3.14159265f, Jump = 12.f, Meet = 6.f;
	std::vector<FSpot> Trail;
	float Before = 1e9f;

	bool Judge(int From, float Gap, FCropLoop& Out) const
	{
		const int N = (int)Trail.size() - From;
		if (N < 12) return false;
		// The middle of its area, not of its points: those lie closer together where the car was slow.
		const float X0 = Trail[From].X, Y0 = Trail[From].Y;
		float Area = 0.f, Mx = 0.f, My = 0.f; int Grown = 0;
		for (int i = 0; i < N; ++i)
		{
			const FSpot& A = Trail[From + i]; const FSpot& B = Trail[From + (i + 1) % N];
			const float C = (A.X - X0) * (B.Y - Y0) - (B.X - X0) * (A.Y - Y0);
			Area += C * .5f; Mx += (A.X + B.X - 2.f * X0) * C; My += (A.Y + B.Y - 2.f * Y0) * C; Grown += A.bCorn;
		}
		if (std::fabs(Area) < 1.f || Grown < Corn * N) return false;
		Mx = X0 + Mx / (6.f * Area); My = Y0 + My / (6.f * Area);
		float Sum = 0.f, Way = 0.f;
		std::vector<float> R(N), W(N);
		for (int i = 0; i < N; ++i)
		{
			const FSpot& A = Trail[From + i]; const FSpot& B = Trail[From + (i + 1) % N];
			R[i] = std::hypot(A.X - Mx, A.Y - My); W[i] = std::hypot(B.X - A.X, B.Y - A.Y);
			Sum += R[i] * W[i]; Way += W[i];
		}
		const float Mean = Sum / Way;
		// An eight, or a road there and back, has hardly any area for its size.
		if (Mean * 2.f < Least || Mean * 2.f > Most || std::fabs(Area) < .55f * Pi * Mean * Mean) return false;
		float Off = 0.f;
		for (int i = 0; i < N; ++i) Off += (R[i] - Mean) * (R[i] - Mean) * W[i];
		const float Bad = std::sqrt(Off / Way) / Mean + .15f * std::max(Gap - 1.f, 0.f) / Mean;
		// 3% off is still perfect, and every further 2.6% costs a point.
		Out.Score = std::clamp((int)std::lround(10.f - std::max(Bad * Strict - .03f, 0.f) / .026f), 1, 10);
		Out.X = Mx; Out.Y = My; Out.Radius = Mean; Out.Rim.clear();
		for (int i = 0; i < N; ++i) Out.Rim.push_back({ Trail[From + i].X, Trail[From + i].Y });
		return true;
	}
};
