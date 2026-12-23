// Wing beats. Uv.x is how far out on the wing a point is, to the left or right, in metres. Bird: phase, strength, number.
float Side = sign(Uv.x), Out = max(abs(Uv.x) - .10, 0) * (1 - Uv.y), Tip = max(Out - .45, 0);
float Beat = Bird.y;
// Gliding wings aren't still either: they ride the bumps in the wind.
float A = .07 + Beat * .78 * sin(Bird.x) + .035 * sin(T * 1.9 + Bird.z * 2.3) * (1 - saturate(Beat));
float B = Beat * .75 * sin(Bird.x - 1.0) - .10;
float3 O;
O.x = -abs(Beat * cos(Bird.x)) * Out * .10;
O.y = Side * (Out * (cos(A) - 1) + Tip * (cos(A + B) - cos(A)));
O.z = Out * sin(A) + Tip * (sin(A + B) - sin(A)) - Beat * .06 * sin(Bird.x);
return O * 100;
