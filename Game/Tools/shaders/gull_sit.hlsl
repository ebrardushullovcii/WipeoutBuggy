// Turning and nodding heads. On the head Uv.x is how far a point is to the side, Rest how far ahead of and above the neck. Bird: look, nod, number.
float Yaw = Bird.x * 1.05, Dip = Bird.y * .85, H = saturate(Uv.y);
float3 P = float3(Rest.x, Uv.x, Rest.y), Q = P;
Q.xz = float2(P.x * cos(Dip) + P.z * sin(Dip), P.z * cos(Dip) - P.x * sin(Dip));
Q.xy = float2(Q.x * cos(Yaw) - Q.y * sin(Yaw), Q.x * sin(Yaw) + Q.y * cos(Yaw));
float3 O = (Q - P) * H;
O.z += .008 * sin(T * 2.2 + Bird.z);
O.x += Bird.y * .07 * H;
return O * 100;
