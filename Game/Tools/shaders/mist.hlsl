// A soft ball of spray: thick in the middle, nothing at the rim, and it melts into whatever it touches.
float Rim = saturate(dot(normalize(Up), ToEye));
float Soft = saturate((SceneZ - PixelZ) / 90) * saturate((PixelZ - 220) / 420);
return saturate(Solid * Rim * Rim * Soft);
