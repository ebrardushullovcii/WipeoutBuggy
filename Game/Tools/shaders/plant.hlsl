// One breeze over the whole island. Sway is the painted weight: 0 at the foot, 1 at the soft tips. Root is where the plant stands.
float High = max(Pos.z - Root.z, 0), Phase = dot(Root.xy, float2(.0021, .0013));
// Gusts roll across the hills, so neighbours bend one after the other.
float Gust = .55 + .45 * sin(T * .42 - Phase * .45);
float Wave = sin(T * 1.45 - Phase) + .35 * sin(T * 3.3 - Phase * 2.1);
float Travel = (2.5 + .02 * High) * Strength;
float Flutter = sin(T * 6.1 + dot(Pos, float3(.031, .027, .02))) * (.25 + .5 * Gust);
return float3(float2(.83, .56) * (Wave * Gust + .6 * Gust) * Travel, (Flutter * .45 - abs(Wave) * .15) * Travel) * Sway;
