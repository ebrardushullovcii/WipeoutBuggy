# WildPicture Plugin

Runtime rendering helpers for iPhone (and PC testing):

1. **In-between pictures (`WildPicture.cpp` / `Between.usf`):** 60-drawn / 120-shown camera & mover reprojection controlled by `r.Wild.Double`.
2. **Single-pass mobile spatial upscaler (`SharpUpscale.cpp` / `SharpUpscale.usf`):** replaces Unreal's default mobile bilinear upscale (`EPass::PrimaryUpscale`) after FXAA / SMAA and before Slate UI / signs.
   - `r.Sharp.Method`: `0` Unreal default (off), `1` SGSR 1 (Snapdragon), `2` FSR 1 (EASU + fused inline RCAS).
   - `r.Sharp.Strength`: `0.0` to `1.0` sharpening strength (default `0.45`).
   - Game-side controls: F1 > **Sharp enlarging**, `-SharpUpscale=SGSR|FSR`, `-SharpStrength=0.45`, `-SpeedOn=SharpUpscale=1|2`, `-SpeedCompare=SharpUpscale`.
   - When active (`r.Sharp.Method > 0`), `SharpUpscalePage.cpp` automatically zeroes `r.Tonemapper.Sharpen` via `FSharedSettings` so the image is never sharpened twice, and restores `r.Tonemapper.Sharpen` when turned back off.

   - `r.Sharp.Road`: the road streaks past, about `1` in a race and `0` for off. Eight samples along the way the camera moves, only on what lies lower than the car's wheels and within `r.Sharp.RoadReach` metres. Pictures made up by `r.Wild.Double` don't have it yet.

## Third-Party Notices

### Snapdragon Game Super Resolution (SGSR 1)
Adapted in `Shaders/Private/SharpUpscale.usf` (`DIM_METHOD == 1`) from Qualcomm's Snapdragon Game Super Resolution (<https://github.com/SnapdragonStudios/snapdragon-gsr>).

```text
Copyright (c) 2023, Qualcomm Innovation Center, Inc. All rights reserved.

Redistribution and use in source and binary forms, with or without modification,
are permitted provided that the following conditions are met:

1. Redistributions of source code must retain the above copyright notice, this
   list of conditions and the following disclaimer.
2. Redistributions in binary form must reproduce the above copyright notice,
   this list of conditions and the following disclaimer in the documentation
   and/or other materials provided with the distribution.
3. Neither the name of the copyright holder nor the names of its contributors
   may be used to endorse or promote products derived from the distribution
   without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND
ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE FOR
ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES
(INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES;
LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON
ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
(INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
```

### AMD FidelityFX Super Resolution 1.0 (FSR 1)
Adapted in `Shaders/Private/SharpUpscale.usf` (`DIM_METHOD == 2`) from AMD FidelityFX Super Resolution 1.0 (<https://github.com/GPUOpen-Effects/FidelityFX-FSR>).

```text
Copyright (c) 2021 Advanced Micro Devices, Inc. All rights reserved.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
