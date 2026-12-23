// Which part of the sheet to read. Uv: 0 to 1 over the quad. Grid: columns, rows. Frame: 0, 1, 2 ... left to right, then the next row.
float F = floor(Frame + 0.001);
return (float2(fmod(F, Grid.x), floor(F / Grid.x)) + saturate(Uv)) / Grid;
