# Builds the harness: the game's own C++ on the small engine in engine/. Needs Linux, clang 18 or newer and Python 3.
# make            builds build/play
# make PROFILE=write, then PROFILE=read: a faster one, which harness.py build --fast does. It learns from a few rounds which code runs the most.
GAME ?= ../Game/Source/WipeoutBuggy
OUT  ?= build
CXX  := clang++
CCACHE ?= auto
BASE_FLAGS := -std=c++20 -fms-extensions -ffp-contract=off -fno-exceptions -fno-math-errno -DWITH_EDITOR=0 -DUE_TEST_WINDOWS=0 -DUE_BUILD_SHIPPING=0 -DWB_HARNESS=1 -w -isystem engine -isystem $(OUT)/inc -I$(GAME)
BASE_FLAGS += $(if $(filter write,$(PROFILE)),-fprofile-instr-generate)$(if $(filter read,$(PROFILE)),-fprofile-instr-use=$(OUT)/rounds.profdata -Wno-everything)
WRAP := -Wl,--wrap=_ZN10ARoundGame12SurferBeatenER7FSurferRK11FDamageFrom -Wl,--wrap=_ZN6ACrowd4DrawEf -Wl,--wrap=_ZN8AArsenal4DrawEf -Wl,--wrap=_ZN10UPuffField3AddERK5FPuff -Wl,--wrap=_ZN10UPuffField7AdvanceEf $(if $(filter write,$(PROFILE)),-fprofile-instr-generate)

# Use ccache automatically when installed, unless disabled, profiling, or CXX already wraps ccache.
COMPILE := $(CXX)
ifneq ($(CCACHE),0)
ifeq ($(PROFILE),)
  CCACHE_BIN := $(shell command -v ccache 2>/dev/null)
  CXX_PATH   := $(shell command -v $(CXX) 2>/dev/null)
  ifneq ($(CCACHE_BIN),)
    ifeq ($(shell head -c 512 "$(CXX_PATH)" 2>/dev/null | tr '\0' ' ' | grep -q ccache && echo yes),)
      ifneq ($(notdir $(shell readlink -f "$(CXX_PATH)" 2>/dev/null)),ccache)
        export CCACHE_SLOPPINESS ?= pch_defines,time_macros,include_file_mtime,include_file_ctime
        export CCACHE_DEPEND ?= 1
        COMPILE := $(CCACHE_BIN) $(CXX)
        BASE_FLAGS += -Xclang -fno-pch-timestamp
      endif
    endif
  endif
endif
endif

FLAGS      := $(BASE_FLAGS) -O3 -march=native -g1
COLD_FLAGS := $(BASE_FLAGS) -O0
# Match MSVC C4458 on the PC: a local or parameter hiding a class member is an error in Game/Source.
SHADOW_FLAGS    := -Wno-everything -Werror=shadow -Werror=shadow-field-in-constructor -Werror=shadow-uncaptured-local
GAME_FLAGS      := $(filter-out -w,$(FLAGS)) $(SHADOW_FLAGS)
COLD_GAME_FLAGS := $(filter-out -w,$(COLD_FLAGS)) $(SHADOW_FLAGS)

# Refresh generated headers and GameClasses.cpp before checking rules, without forcing a PCH rebuild on unchanged headers.
_GEN := $(shell python3 engine/generate.py "$(GAME)" "$(OUT)" "$(OUT)/stamp" 1>&2 && echo ok)
ifneq ($(_GEN),ok)
  $(error engine/generate.py failed)
endif

GAMEOBJ := $(filter-out $(OUT)/game/PlantDraw.o $(OUT)/game/FilmTape.o $(OUT)/game/SpeedMaterials.o,$(patsubst $(GAME)/%.cpp,$(OUT)/game/%.o,$(wildcard $(GAME)/*.cpp)))
# UI, menus, F1 pages, art/looks/shadows/sound and Unreal-only test files do not run in hot simulation loops; -O0 saves clean-build optimization time.
COLD_PATTERNS := \
	$(OUT)/game/%Page.o $(OUT)/game/%Pages.o \
	$(OUT)/game/%Screen.o $(OUT)/game/%Screens.o \
	$(OUT)/game/%Look.o $(OUT)/game/%Looks.o \
	$(OUT)/game/%Art.o $(OUT)/game/%Skin.o $(OUT)/game/%SkinTools.o \
	$(OUT)/game/%Shadows.o $(OUT)/game/%ShadowReport.o \
	$(OUT)/game/%Sound.o $(OUT)/game/%Shows.o \
	$(OUT)/game/Menu%.o $(OUT)/game/Speed%.o $(OUT)/game/Tune%.o \
	$(OUT)/game/SoundBoard.o $(OUT)/game/MapMusic.o $(OUT)/game/CarVoice.o \
	$(OUT)/game/DriveHud.o $(OUT)/game/EnemyDress.o $(OUT)/game/TankHats.o \
	$(OUT)/game/FlatPaint.o $(OUT)/game/OnePaint.o \
	$(OUT)/game/LightShapes.o $(OUT)/game/LighterTools.o $(OUT)/game/SceneryCasters.o \
	$(OUT)/game/ViewCull.o $(OUT)/game/CutWithoutPicture.o $(OUT)/game/FadingAir.o \
	$(OUT)/game/LongPictures.o $(OUT)/game/LookFilm.o \
	$(OUT)/game/SignKit.o $(OUT)/game/ShoreKit.o $(OUT)/game/FrameBlackBox.o \
	$(OUT)/game/ProofTest.o $(OUT)/game/TowerTest.o $(OUT)/game/WeaponTest.o \
	$(OUT)/game/SettingsTest.o $(OUT)/game/MapTestDrives.o $(OUT)/game/MapTour.o \
	$(OUT)/game/LoadBook.o $(OUT)/game/DrainSky.o $(OUT)/game/FirstLook.o
COLDOBJ := $(filter $(COLD_PATTERNS),$(GAMEOBJ))
HOTOBJ  := $(filter-out $(COLDOBJ),$(GAMEOBJ))
OWNOBJ  := $(patsubst engine/%.cpp,$(OUT)/engine/%.o,$(wildcard engine/*.cpp)) $(patsubst %.cpp,$(OUT)/own/%.o,$(wildcard *.cpp))
OPENOBJ := $(OUT)/own/Rounds.o $(OUT)/own/Saves.o $(OUT)/own/RandomPlayer.o $(OUT)/own/ClockReset.o $(OUT)/own/Mechanics.o

$(OUT)/play: $(GAMEOBJ) $(OWNOBJ) $(OUT)/GameClasses.o
	$(CXX) $^ $(WRAP) -lz -lpthread -o $@

$(OUT)/game.pch: $(GAME)/WipeoutBuggyPCH.h $(wildcard engine/*.h)
	@mkdir -p $(@D); $(COMPILE) $(FLAGS) -MMD -MT $@ -MF $@.d -x c++-header $(GAME)/WipeoutBuggyPCH.h -o $@
$(OUT)/cold.pch: $(GAME)/WipeoutBuggyPCH.h $(wildcard engine/*.h)
	@mkdir -p $(@D); $(COMPILE) $(COLD_FLAGS) -MMD -MT $@ -MF $@.d -x c++-header $(GAME)/WipeoutBuggyPCH.h -o $@
$(OUT)/open.pch: $(GAME)/WipeoutBuggyPCH.h $(wildcard engine/*.h)
	@mkdir -p $(@D); $(COMPILE) $(FLAGS) -fno-access-control -MMD -MT $@ -MF $@.d -x c++-header $(GAME)/WipeoutBuggyPCH.h -o $@
$(HOTOBJ): $(OUT)/game/%.o: $(GAME)/%.cpp $(OUT)/game.pch
	@mkdir -p $(@D); $(COMPILE) $(GAME_FLAGS) -MMD -include-pch $(OUT)/game.pch -c $< -o $@
$(COLDOBJ): $(OUT)/game/%.o: $(GAME)/%.cpp $(OUT)/cold.pch
	@mkdir -p $(@D); $(COMPILE) $(COLD_GAME_FLAGS) -MMD -include-pch $(OUT)/cold.pch -c $< -o $@
$(OUT)/GameClasses.o: $(OUT)/GameClasses.cpp $(OUT)/cold.pch
	@mkdir -p $(@D); $(COMPILE) $(COLD_GAME_FLAGS) -MMD -include-pch $(OUT)/cold.pch -c $< -o $@
$(OUT)/engine/%.o: engine/%.cpp $(wildcard engine/*.h)
	@mkdir -p $(@D); $(COMPILE) $(FLAGS) -MMD -Wall -c $< -o $@
$(OUT)/own/%.o: %.cpp $(OUT)/game.pch
	@mkdir -p $(@D); $(COMPILE) $(FLAGS) -DHARNESS_DIR='"$(CURDIR)"' -MMD -include-pch $(OUT)/game.pch -c $< -o $@
# These reach into the game's private parts, so they share a precompiled header built with -fno-access-control.
$(OPENOBJ): $(OUT)/own/%.o: %.cpp $(OUT)/open.pch
	@mkdir -p $(@D); $(COMPILE) $(FLAGS) -fno-access-control -MMD -include-pch $(OUT)/open.pch -c $< -o $@
-include $(wildcard $(OUT)/*.pch.d) $(OUT)/GameClasses.d $(wildcard $(OUT)/engine/*.d) $(wildcard $(OUT)/game/*.d) $(wildcard $(OUT)/own/*.d)
