# Road Trip for the browser, to drive the mode before Unreal has its level. Needs Emscripten: put emcc on the PATH.
# make -C harness/web -j4      then open the folder out with any small web server: python3 -m http.server
H    := ..
GAME := $(H)/../Game/Source/WipeoutBuggy
OUT  ?= build
FLAGS := -sUSE_ZLIB=1 -std=c++20 -fms-extensions -O2 -msimd128 -ffp-contract=off -fno-exceptions -fno-math-errno -DWITH_EDITOR=0 -DUE_TEST_WINDOWS=0 -DUE_BUILD_SHIPPING=0 -DWB_HARNESS=1 -DWB_PLAYABLE=1 -DHARNESS_DIR='"/harness"' -w -isystem $(H)/engine -isystem $(OUT)/inc -I$(GAME) -I$(H)
GAMEOBJ := $(patsubst $(GAME)/%.cpp,$(OUT)/game/%.o,$(filter-out %/PlantDraw.cpp %/FilmTape.cpp %/SpeedMaterials.cpp %/PooledMeshProxy.cpp,$(wildcard $(GAME)/*.cpp)))
OWN := Assets Stage Films Materials Plants PooledMeshes
OBJ := $(GAMEOBJ) $(patsubst $(H)/engine/%.cpp,$(OUT)/engine/%.o,$(wildcard $(H)/engine/*.cpp)) $(OWN:%=$(OUT)/own/%.o) $(OUT)/GameClasses.o $(OUT)/TripWeb.o

out/trip.js: $(OBJ) $(wildcard $(H)/../data/*.csv) $(wildcard $(H)/art/*.json)
	@mkdir -p out
	em++ -O2 $(OBJ) -o $@ -sALLOW_MEMORY_GROWTH -sINITIAL_MEMORY=256MB -sSTACK_SIZE=4MB -sMODULARIZE -sEXPORT_NAME=Trip -sEXPORTED_FUNCTIONS=_main,_malloc,_free -sEXPORTED_RUNTIME_METHODS=cwrap,HEAPF32,HEAP32,UTF8ToString,setValue,getValue -sENVIRONMENT=web,node -sINCOMING_MODULE_JS_API=wasmBinary,print,printErr -sUSE_ZLIB=1 \
		--embed-file $(H)/../data@/game/data --embed-file $(H)/../Game/Config@/game/Game/Config --embed-file $(H)/art@/harness/art --embed-file $(H)/../art/sound/sounds.csv@/game/Game/Content/Data/sounds.csv

$(OUT)/stamp: $(H)/engine/generate.py $(wildcard $(GAME)/*.h) $(wildcard $(GAME)/*.cpp)
	python3 $(H)/engine/generate.py $(GAME) $(OUT) && touch $@
$(OUT)/game.pch: $(wildcard $(H)/engine/*.h) $(GAME)/WipeoutBuggyPCH.h | $(OUT)/stamp
	em++ $(FLAGS) -x c++-header $(GAME)/WipeoutBuggyPCH.h -o $@
$(OUT)/game/%.o: $(GAME)/%.cpp $(OUT)/game.pch
	@mkdir -p $(@D); em++ $(FLAGS) -MMD -MP -include-pch $(OUT)/game.pch -c $< -o $@
$(OUT)/GameClasses.o: $(OUT)/stamp $(OUT)/game.pch
	em++ $(FLAGS) -include-pch $(OUT)/game.pch -c $(OUT)/GameClasses.cpp -o $@
$(OUT)/engine/%.o: $(H)/engine/%.cpp $(wildcard $(H)/engine/*.h)
	@mkdir -p $(@D); em++ $(FLAGS) -c $< -o $@
$(OUT)/own/%.o: $(H)/%.cpp $(OUT)/game.pch
	@mkdir -p $(@D); em++ $(FLAGS) -MMD -MP -include-pch $(OUT)/game.pch -c $< -o $@
$(OUT)/TripWeb.o: TripWeb.cpp $(H)/TripBot.h $(OUT)/stamp
	em++ $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
-include $(wildcard $(OUT)/game/*.d) $(wildcard $(OUT)/own/*.d) $(OUT)/TripWeb.d
