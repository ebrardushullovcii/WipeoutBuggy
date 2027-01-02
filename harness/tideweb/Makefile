# Tower defense for the browser, to play it anywhere, also on a phone. Needs Emscripten: put emcc on the PATH.
# make -j4 && python3 pack.py          then open out/tide.html. pack.py needs Pillow and fontTools.
H    := ..
GAME := $(H)/../Game/Source/WipeoutBuggy
B    ?= build
FLAGS := -std=c++20 -fms-extensions -O2 -ffp-contract=off -fno-exceptions -fno-math-errno -DWITH_EDITOR=0 -DUE_TEST_WINDOWS=0 -DUE_BUILD_SHIPPING=0 -DWB_HARNESS=1 -DHARNESS_DIR='"/harness"' -w -sUSE_ZLIB=1 -isystem $(H)/engine -isystem $(H)/build/inc -isystem $(B)/inc -I$(B)/src -I.
# The game's files and the shims lie side by side in one folder, so every "include" finds the shim first.
# The island in 3D needs Unreal. The browser shows pictures of it (sprites.py) from the same camera (TideLens.h), and TideScene.h puts everybody on it.
<<<<<<< HEAD
REAL := $(foreach F,TideWorld TideLand TideLooks TideIslandShow TideLandTest TideCrew TideMarks TideSprites TidePlays TideHitShow TideLegendShow TideTalentShow TideRaceWorld,$(GAME)/$(F).cpp $(GAME)/$(F).h)
=======
# Whatever needs one of these headers draws in Unreal's world, so new files of that kind are left out by themselves.
REAL := $(shell grep -lE '#include "Tide(Crew|IslandShow|Land|World|Life|Stones|Looks|Marks)\.h"' $(GAME)/Tide*.cpp) $(GAME)/TidePlays.cpp
REAL += $(REAL:.cpp=.h)
>>>>>>> 3e97732955cc (Tower Defense: the journey's map shows its roads, and the ones on from an island light up)
TIDE := $(filter-out $(GAME)/MenuTide.cpp $(REAL),$(wildcard $(GAME)/Tide*.cpp)) $(GAME)/TowerSignsDraw.cpp $(GAME)/MenuKit.cpp
NEED := $(filter-out $(REAL),$(wildcard $(GAME)/Tide*)) $(GAME)/TowerSigns.h $(GAME)/TowerSignsDraw.cpp $(GAME)/MenuKit.h $(GAME)/MenuKit.cpp $(GAME)/GameModes.h $(GAME)/TuneMenu.h $(GAME)/TuneGroups.h
OBJ  := $(patsubst $(GAME)/%.cpp,$(B)/%.o,$(TIDE)) $(B)/TideWeb.o $(patsubst $(H)/engine/%.cpp,$(B)/engine/%.o,$(wildcard $(H)/engine/*.cpp))

STACK_FLAG := $(shell em++ --version 2>/dev/null | grep -qE '3\.1\.([0-9]|[12][0-6])([^0-9]|$$)' && echo -sTOTAL_STACK=1MB || echo -sSTACK_SIZE=1MB)
out/tide.js: $(OBJ)
	@mkdir -p out
	em++ -O2 $(OBJ) -o $@ -sUSE_ZLIB=1 -sALLOW_MEMORY_GROWTH $(STACK_FLAG) -sMODULARIZE -sEXPORT_NAME=Tide -sERROR_ON_UNDEFINED_SYMBOLS=1 -sEXPORTED_FUNCTIONS=_malloc,_free -sEXPORTED_RUNTIME_METHODS=cwrap,HEAPF32,HEAP32,UTF8ToString,lengthBytesUTF8,stringToUTF8,getValue -sENVIRONMENT=web -sINCOMING_MODULE_JS_API=wasmBinary,print,printErr --no-entry
$(B)/inc/stamp: $(H)/engine/generate.py
	@mkdir -p $(@D); python3 $(H)/engine/generate.py $(GAME) $(B) >/dev/null; touch $@
$(B)/src/stamp: $(NEED) $(wildcard shim/*) $(GAME)/SignKit.h
	@mkdir -p $(@D); for f in $(abspath $(NEED) $(wildcard shim/*)); do ln -sf $$f $(B)/src/; done
	@{ echo '#pragma once'; echo 'struct FWebGeo { float A = 1, B = 0, C = 0, D = 1, X = 0, Y = 0; };'; sed -e 's/#pragma once//' -e 's/const FGeometry& InGeo/const FWebGeo\& InGeo/' -e 's/FGeometry Geo;/FWebGeo Geo;/' $(GAME)/SignKit.h; } > $(B)/src/SignKit.h; touch $@
$(B)/Tide%.o: $(GAME)/Tide%.cpp $(B)/src/stamp $(B)/inc/stamp
	em++ $(FLAGS) -MMD -MP -include CoreMinimal.h -c $(B)/src/Tide$*.cpp -o $@
$(B)/TowerSignsDraw.o: $(GAME)/TowerSignsDraw.cpp $(B)/src/stamp $(B)/inc/stamp
	em++ $(FLAGS) -MMD -MP -include CoreMinimal.h -c $(B)/src/TowerSignsDraw.cpp -o $@
$(B)/MenuKit.o: $(GAME)/MenuKit.cpp $(B)/src/stamp $(B)/inc/stamp
	em++ $(FLAGS) -MMD -MP -include CoreMinimal.h -c $(B)/src/MenuKit.cpp -o $@
$(B)/TideWeb.o: TideWeb.cpp TideScene.h $(B)/src/stamp $(B)/inc/stamp
	em++ $(FLAGS) -MMD -MP -include CoreMinimal.h -c $< -o $@
$(B)/engine/%.o: $(H)/engine/%.cpp $(B)/inc/stamp
	@mkdir -p $(@D); em++ $(FLAGS) -c $< -o $@
-include $(wildcard $(B)/*.d)
