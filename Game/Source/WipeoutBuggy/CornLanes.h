#pragma once
// Which corn is flat, and the way to the water tank over it. Plain C++ without Unreal, from art/map-corn/game, where test-lanes.cpp checks it against the simulator.
// Here it can also mow a strip for the whole round, and lay down or stand up everything.
//
// A metre on a flattened lane counts as one metre, a metre anywhere else as Detour metres. One field of these distances over the whole map answers everything:
// where a lane is worth it, and which way to walk from any place. It has no dead ends, so nobody gets trapped, and nobody ever walks more than Detour times their direct way.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <functional>
#include <queue>
#include <utility>
#include <vector>

class FCornLanes
{
public:
	static constexpr int Cell = 3;         // metres
	static constexpr float Never = 1e9f;
	static constexpr int16_t Always = 30000; // flat until everything stands up again
	float Detour = 3.5f;                   // F1: how much longer a way they accept
	float Worth = 0.1f;                    // a lane has to save at least this share, otherwise they keep their own plan
	float Half = 3.f;                      // F1: metres to each side of the car that go flat
	int Waves = 2;                         // F1: flat in the wave it was driven over and in the next ones

	/** Only what lies flat, without any ways to walk: columns and rows of patches, and the corner in metres. */
	void Lay(int InCols, int InRows, float InX0, float InY0)
	{
		W = InCols; H = InRows; X0 = InX0; Y0 = InY0;
		Last.assign(W * H, -99); Way.clear(); Direct.clear(); bDirty = false;
	}

	/** The walking grid in squares of 1 m: columns, rows, corner, heights in metres, and the metres to the tank, negative where nobody gets there. */
	void Start(int InW, int InH, float InX0, float InY0, const std::function<float(int)>& Height, const std::function<float(int)>& ToTank)
	{
		Lay(InW / Cell, InH / Cell, InX0, InY0);
		const int N = W * H;
		Z.assign(N, 0.f); Open.assign(N, 0); Seeds.clear();
		for (int v = 0; v < H; ++v) for (int u = 0; u < W; ++u)
		{
			int Many = 0; float Sum = 0.f;
			for (int k = 0; k < Cell * Cell; ++k) if (const int i = (v * Cell + k / Cell) * InW + u * Cell + k % Cell; ToTank(i) >= 0.f) { ++Many; Sum += Height(i); }
			const int j = v * W + u;
			Open[j] = Many >= 6; Z[j] = Many ? Sum / Many : 0.f;
			if (ToTank((v * Cell + 1) * InW + u * Cell + 1) == 0.f) { Seeds.push_back(j); Open[j] = 1; }
		}
		Direct = Spread(1.f);
	}

	int Of(float X, float Y) const { const int u = (int)std::floor((X - X0) / Cell), v = (int)std::floor((Y - Y0) / Cell); return u < 0 || v < 0 || u >= W || v >= H ? -1 : v * W + u; }
	bool IsFlat(int i) const { return Wave - Last[i] < Waves; }
	void NewWave(int To) { if (To != Wave) { Wave = To; bDirty = true; } }

	/** The car's wheels went from A to B on the ground. */
	void Drive(float Ax, float Ay, float Bx, float By) { Flatten(Ax, Ay, Bx, By, Half, (int16_t)Wave); }
	/** The same, but this many metres to each side, and it stays flat until StandUp. */
	void Mow(float Ax, float Ay, float Bx, float By, float Wide) { Flatten(Ax, Ay, Bx, By, Wide, Always); }
	/** Everything, for as long as a lane stays flat. */
	void LieDown() { for (int16_t& L : Last) L = std::max(L, (int16_t)Wave); bDirty = true; }
	void StandUp() { std::fill(Last.begin(), Last.end(), (int16_t)-99); bDirty = true; }

	/** For a save: the wave every patch was last laid down in, -99 for never and Always for a mown one. */
	const std::vector<int16_t>& LaidDown() const { return Last; }
	/** And one of them from a save. It never makes a patch stand up. */
	void PutBack(int i, int16_t In) { if (i >= 0 && i < (int)Last.size() && In > Last[i]) { Last[i] = In; bDirty = true; } }

	/** Once a second is enough, and it does nothing if nothing changed. Can run on another thread on a copy. */
	void Update() { if (bDirty) { Way = Spread(Detour); bDirty = false; } }

	/** Is there a lane worth taking from here? Whoever is on one (bOn) stays until it stops paying off. */
	bool Wants(float X, float Y, bool bOn) const
	{
		const int i = Of(X, Y);
		if (Way.empty() || i < 0 || Way[i] >= Never || Direct[i] < 20.f) return false;
		return Way[i] < Detour * Direct[i] * (bOn ? .995f : 1.f - Worth);
	}

	/** The direction to walk from here. False when there's none. */
	bool Down(float X, float Y, float& OutX, float& OutY) const
	{
		const int i = Of(X, Y);
		if (Way.empty() || i < 0 || Way[i] >= Never) return false;
		float Best = 0.f;
		Around(i, [&](int j, bool bSlant)
		{
			const float L = Cell * (bSlant ? 1.41421f : 1.f);
			if (std::abs(Z[i] - Z[j]) > .84f * L + .3f) return;
			const float G = (Way[i] - Way[j]) / (bSlant ? 1.41421f : 1.f);
			if (G <= Best) return;
			Best = G;
			const float Dx = X0 + (j % W + .5f) * Cell - X, Dy = Y0 + (j / W + .5f) * Cell - Y, L2 = std::max(std::hypot(Dx, Dy), 1e-3f);
			OutX = Dx / L2; OutY = Dy / L2;
		});
		return Best > 0.f;
	}

	int W = 0, H = 0;
	std::vector<float> Direct, Way;       // metres to the tank: as if there were no lanes, and with them

	/** Something changed since the last Update. */
	bool bDirty = false;

private:
	void Flatten(float Ax, float Ay, float Bx, float By, float Wide, int16_t Until)
	{
		const int N = std::max(1, (int)std::ceil(std::hypot(Bx - Ax, By - Ay) / 1.5f));
		for (int k = 0; k <= N; ++k)
		{
			const float X = Ax + (Bx - Ax) * k / N, Y = Ay + (By - Ay) * k / N;
			const auto Col = [&](float V, float From, int Most) { return std::clamp((int)std::floor((V - From) / Cell), 0, Most - 1); };
			for (int v = Col(Y - Wide, Y0, H); v <= Col(Y + Wide, Y0, H); ++v) for (int u = Col(X - Wide, X0, W); u <= Col(X + Wide, X0, W); ++u)
			{
				const float Dx = X0 + (u + .5f) * Cell - X, Dy = Y0 + (v + .5f) * Cell - Y;
				if (Dx * Dx + Dy * Dy > Wide * Wide) continue;
				const int i = v * W + u;
				if (!IsFlat(i)) bDirty = true;
				Last[i] = std::max(Last[i], Until);
			}
		}
	}

	template <class F> void Around(int i, F&& Do) const
	{
		const int u = i % W, v = i / W;
		for (int b = -1; b <= 1; ++b) for (int a = -1; a <= 1; ++a)
		{
			const int x = u + a, y = v + b;
			if ((!a && !b) || x < 0 || y < 0 || x >= W || y >= H || !Open[y * W + x]) continue;
			if (a && b && (!Open[v * W + x] || !Open[y * W + u])) continue;
			Do(y * W + x, a && b);
		}
	}

	std::vector<float> Spread(float Elsewhere) const
	{
		std::vector<float> D(W * H, Never);
		using FStep = std::pair<float, int>;
		std::priority_queue<FStep, std::vector<FStep>, std::greater<FStep>> Next;
		for (const int s : Seeds) { D[s] = 0.f; Next.push({ 0.f, s }); }
		const auto Cost = [&](int i) { return IsFlat(i) ? 1.f : Elsewhere; };
		while (!Next.empty())
		{
			const auto [Far, i] = Next.top(); Next.pop();
			if (Far > D[i]) continue;
			Around(i, [&](int j, bool bSlant)
			{
				const float L = Cell * (bSlant ? 1.41421f : 1.f), Rise = std::abs(Z[i] - Z[j]);
				if (Rise > .84f * L + .3f) return;
				const float To = Far + L * (1.f + .8f * Rise / L) * (Cost(i) + Cost(j)) / 2.f;
				if (To < D[j] - .01f) { D[j] = To; Next.push({ To, j }); }
			});
		}
		return D;
	}

	float X0 = 0.f, Y0 = 0.f;
	int Wave = 1;
	std::vector<float> Z;
	std::vector<uint8_t> Open;
	std::vector<int16_t> Last;
	std::vector<int> Seeds;
};
