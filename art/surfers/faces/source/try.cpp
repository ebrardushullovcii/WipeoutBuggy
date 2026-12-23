// Runs faces.hlsl, word for word, over a whole crowd picture. try <base.rgb> <faces.rgb> <face> <out.rgb> <how much.gray>   (raw pictures: 4096x4096 and 2048x1024, 8 bit)
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <vector>
struct float3 { float r, g, b; };
struct float2 { float x, y; float2() {} float2(float a, float b) : x(a), y(b) {} float2(float a) : x(a), y(a) {} void operator-=(float2 o) { x -= o.x; y -= o.y; } };
#define OP(o) static float2 operator o(float2 a, float2 b) { return float2(a.x o b.x, a.y o b.y); }
OP(+) OP(-) OP(*) OP(/)
struct float4 { float3 rgb; float a; float4(float3 c, float k) : rgb(c), a(k) {} };
static float2 floor(float2 a) { return float2(std::floor(a.x), std::floor(a.y)); }
static float saturate(float a) { return a < 0 ? 0 : a > 1 ? 1 : a; }
static float min(float a, float b) { return a < b ? a : b; }
static float2 clamp(float2 a, float l, float h) { return float2(fmin(fmax(a.x, l), h), fmin(fmax(a.y, l), h)); }
static float3 lerp(float3 a, float3 b, float k) { return {a.r + (b.r - a.r) * k, a.g + (b.g - a.g) * k, a.b + (b.b - a.b) * k}; }
static float dot(float2 a, float2 b) { return a.x * b.x + a.y * b.y; }
static float2 ddx(float2) { return float2(1.f / 4096, 0); }
static float2 ddy(float2) { return float2(0, 1.f / 4096); }
typedef std::vector<unsigned char> Pic; static int FacesSampler;
static float4 Texture2DSampleGrad(const Pic& T, int, float2 u, float2, float2) {
  float x = u.x * 2048 - .5f, y = u.y * 1024 - .5f; int X = std::floor(x), Y = std::floor(y); float f = x - X, g = y - Y, o[3] = {0, 0, 0};
  for (int j = 0; j < 2; j++) for (int i = 0; i < 2; i++) for (int c = 0; c < 3; c++) o[c] += T[((((Y + j) & 1023) * 2048) + ((X + i) & 2047)) * 3 + c] / 255.f * (i ? f : 1 - f) * (j ? g : 1 - g);
  return float4({o[0], o[1], o[2]}, 1); }
static float4 node(float3 Base, float2 UV, const Pic& Faces, float Face, float Time) {
#include "faces.hlsl"
}
static Pic read(const char* n, size_t s) { Pic p(s); FILE* f = fopen(n, "rb"); if (!f || fread(p.data(), 1, s, f) != s) { puts("wrong size"); exit(1); } fclose(f); return p; }
int main(int, char** a) {
  Pic b = read(a[1], 4096 * 4096 * 3), f = read(a[2], 2048 * 1024 * 3), o = b, k(4096 * 4096); long n = 0; float w = atof(a[3]);
  for (int y = 0; y < 4096; y++) for (int x = 0; x < 4096; x++) { unsigned char* p = &b[(y * 4096 + x) * 3]; float4 c = node({p[0] / 255.f, p[1] / 255.f, p[2] / 255.f}, float2((x + .5f) / 4096, (y + .5f) / 4096), f, w, 0); n += c.a > 0; k[y * 4096 + x] = (unsigned char)(c.a * 255 + .5f); float v[3] = {c.rgb.r, c.rgb.g, c.rgb.b}; for (int i = 0; i < 3; i++) o[(y * 4096 + x) * 3 + i] = (unsigned char)(v[i] * 255 + .5f); }
  FILE* m = fopen(a[5], "wb"); fwrite(k.data(), 1, k.size(), m); fclose(m);
  FILE* q = fopen(a[4], "wb"); fwrite(o.data(), 1, o.size(), q); fclose(q); printf("face %s: %ld pixels changed, %.1f%%\n", a[3], n, n / 167772.16);
}
