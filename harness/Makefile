# Builds the harness: the game's own C++ on the small engine in engine/. Needs Linux or a Mac, clang 18 or newer and Python 3.
# make            builds build/play
# make PROFILE=write, then PROFILE=read: a faster one, which harness.py build --fast does. It learns from a few rounds which code runs the most.
# make SAN=address,undefined  builds build-san-address-undefined/play with sanitizers, line numbers and recovery; SAN=thread builds with TSan.
COMMA := ,
GAME ?= ../Game/Source/WipeoutBuggy
SAN  ?=
OUT  ?= $(if $(SAN),build-san-$(subst $(COMMA),-,$(SAN)),$(if $(filter 1,$(COV)),build-cov,build))
CXX  := clang++
MARCH ?= native
FLAGS := -std=c++20 -fms-extensions -O3 -march=$(MARCH) -g1 -ffp-contract=off -fno-exceptions -fno-math-errno -DWITH_EDITOR=0 -DUE_TEST_WINDOWS=0 -DUE_BUILD_SHIPPING=0 -DWB_HARNESS=1 -w -isystem engine -isystem $(OUT)/inc -I$(GAME)
COV_FLAGS := $(if $(filter 1,$(COV)),-O1 -fprofile-instr-generate -fcoverage-mapping)
FLAGS += $(COV_FLAGS)
FLAGS += $(if $(filter write,$(PROFILE)),-fprofile-instr-generate)$(if $(filter read,$(PROFILE)),-fprofile-instr-use=$(OUT)/rounds.profdata -Wno-everything)
SAN_LINK :=
ifneq ($(SAN),)
FLAGS := $(patsubst -O3,-O1,$(patsubst -g1,-g,$(FLAGS))) -fno-omit-frame-pointer -fno-optimize-sibling-calls -fsanitize=$(SAN) -fsanitize-recover=$(SAN)
SAN_LINK := -fsanitize=$(SAN)
endif
# Match MSVC C4458 on the PC: a local or parameter hiding a class member is an error in Game/Source.
# Match MSVC C4099 too, which Unreal turns into an error on the PC: a type announced as a struct and defined as a class, or the other way round.
# Match MSVC C2397 as well: a value in braces that doesn't fit the type it goes into, such as a double for a float. Unreal's own clang build lets it pass.
# It only helps while the small engine gives the types Unreal gives, which engine/UnrealTypes.cpp checks.
# The other errors are mistakes clang finds for free and that next has none of (docs/findings/static-check.md): a number used before it is set,
# a function that ends without a value, a switch that forgets a case, a loop that never moves, a comparison that is always the same.
GAME_FLAGS := $(filter-out -w,$(FLAGS)) -Wno-everything -Werror=shadow -Werror=shadow-field-in-constructor -Werror=shadow-uncaptured-local \
	-Werror=uninitialized -Werror=return-type -Werror=switch -Werror=implicit-fallthrough -Werror=range-loop-construct \
	-Werror=loop-analysis -Werror=tautological-compare -Werror=array-bounds -Werror=division-by-zero \
	-Werror=shift-overflow -Werror=float-overflow-conversion -Werror=unreachable-code-return -Werror=unreachable-code-break \
	-Werror=reorder -Werror=delete-non-virtual-dtor -Werror=mismatched-tags -Werror=c++11-narrowing
WRAP := -Wl,--wrap=_ZN10ARoundGame12SurferBeatenER7FSurferRK11FDamageFrom -Wl,--wrap=_ZN6ACrowd4DrawEf -Wl,--wrap=_ZN8AArsenal4DrawEf -Wl,--wrap=_ZN10UPuffField3AddERK5FPuff -Wl,--wrap=_ZN10UPuffField7AdvanceEf -Wl,--wrap=_ZN9FTowerAct4CopyE5FName -Wl,--wrap=_ZNK9FTowerAct4SpotE5FName -Wl,--wrap=_ZN10FMergedArt7SecondsE5FNameS0_ -Wl,--wrap=_ZN10FMergedArt4SpotE5FNameS0_S0_fR10FTransformf -Wl,--wrap=_ZNK8FPropArt7SecondsE5FNameS0_ -Wl,--wrap=_ZNK8FPropArt4SpotE5FNameS0_S0_f $(if $(filter write,$(PROFILE)),-fprofile-instr-generate)
GAMEOBJ := $(filter-out $(OUT)/game/PlantDraw.o $(OUT)/game/PlayHands.o $(OUT)/game/PaceTest.o $(OUT)/game/FilmTape.o $(OUT)/game/SpeedMaterials.o $(OUT)/game/PooledMeshProxy.o $(OUT)/game/PlainMesh.o,$(patsubst $(GAME)/%.cpp,$(OUT)/game/%.o,$(wildcard $(GAME)/*.cpp)))
OWNOBJ  := $(patsubst engine/%.cpp,$(OUT)/engine/%.o,$(wildcard engine/*.cpp)) $(patsubst %.cpp,$(OUT)/own/%.o,$(wildcard *.cpp))

$(OUT)/play: $(GAMEOBJ) $(OWNOBJ) $(OUT)/GameClasses.o
	$(CXX) $^ $(WRAP) $(SAN_LINK) $(COV_FLAGS) -lz -lpthread -o $@

# The races over Epic's service, against a stand-in for that service. Needs the SDK's headers, which come with Unreal and stay out of this repo:
#   make epic EOS=.../Engine/Source/ThirdParty/EOSSDK/SDK/Include && build/play-epic net .. maps epic
EPIC_FLAGS = $(FLAGS) -Iepic -I$(EOS) -I$(EOS)/Linux -DEOS_PLATFORM_BASE_FILE_NAME='"eos_Linux_base.h"' -DWB_EPIC=1 $(foreach K,PRODUCT SANDBOX DEPLOYMENT CLIENT SECRET,-DWB_EPIC_$(K)='"test"')
epic: $(GAMEOBJ) $(OWNOBJ) $(OUT)/GameClasses.o
	@mkdir -p $(OUT)/epic
	$(CXX) $(EPIC_FLAGS) -include $(GAME)/WipeoutBuggyPCH.h -c $(GAME)/RaceEpicLink.cpp -o $(OUT)/epic/RaceEpicLink.o
	$(CXX) $(EPIC_FLAGS) -include $(GAME)/WipeoutBuggyPCH.h -c epic/Service.cpp -o $(OUT)/epic/Service.o
	$(CXX) $(filter-out $(OUT)/game/RaceEpicLink.o,$^) $(OUT)/epic/RaceEpicLink.o $(OUT)/epic/Service.o $(WRAP) -lz -lpthread -o $(OUT)/play-epic
.PHONY: epic

$(OUT)/stamp: engine/generate.py $(wildcard $(GAME)/*.h) $(wildcard $(GAME)/*.cpp)
	python3 engine/generate.py $(GAME) $(OUT) && touch $@
# The stamp only has to be there first (after the |). A changed game file then builds itself and what includes it, and not all of them.
$(OUT)/game.pch: engine/generate.py $(wildcard engine/*.h) $(GAME)/WipeoutBuggyPCH.h | $(OUT)/stamp
	$(CXX) $(FLAGS) -x c++-header $(GAME)/WipeoutBuggyPCH.h -o $@
$(OUT)/game/%.o: $(GAME)/%.cpp $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(GAME_FLAGS) -MMD -MP -include-pch $(OUT)/game.pch -c $< -o $@
$(OUT)/GameClasses.o: $(OUT)/stamp $(OUT)/game.pch
	$(CXX) $(GAME_FLAGS) -include-pch $(OUT)/game.pch -c $(OUT)/GameClasses.cpp -o $@
$(OUT)/engine/%.o: engine/%.cpp $(wildcard engine/*.h)
	@mkdir -p $(@D); $(CXX) $(FLAGS) -Wall -c $< -o $@
$(OUT)/own/%.o: %.cpp $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -DHARNESS_DIR='"$(CURDIR)"' -MMD -MP -include-pch $(OUT)/game.pch -c $< -o $@
# These reach into the game's private parts, so they're compiled without the shared header file, which would refuse that.
$(OUT)/own/Rounds.o: Rounds.cpp $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
$(OUT)/own/LandTests.o: LandTests.cpp $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
$(OUT)/own/SurroundTests.o: SurroundTests.cpp TripBot.h $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
$(OUT)/own/BossTests.o: BossTests.cpp TripBot.h TripPerson.h $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
$(OUT)/own/FoeTests.o: FoeTests.cpp TripBot.h $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
$(OUT)/own/FeelTests.o: FeelTests.cpp TripBot.h $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
$(OUT)/own/TripPerson.o: TripPerson.cpp TripPerson.h TripBot.h $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
$(OUT)/own/TripRuns.o: TripRuns.cpp TripBot.h TripPerson.h $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
$(OUT)/own/TripBuilds.o: TripBuilds.cpp TripBot.h $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
$(OUT)/own/TripKeyTests.o: TripKeyTests.cpp $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
$(OUT)/own/TripFuzz.o: TripFuzz.cpp TripBot.h $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
$(OUT)/own/TripSaveTests.o: TripSaveTests.cpp TripBot.h $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
# Every piece of Road Trip has a file of tests of its own, and none needs a line here.
$(OUT)/own/Trip%Tests.o: Trip%Tests.cpp TripMore.h $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
$(OUT)/own/ModeTests.o: ModeTests.cpp TripBot.h $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
$(OUT)/own/TripRouteTests.o: TripRouteTests.cpp TripBot.h $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
$(OUT)/own/TripEarnTests.o: TripEarnTests.cpp $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
$(OUT)/own/MenuShots.o: MenuShots.cpp $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
$(OUT)/own/TripScreenShots.o: TripScreenShots.cpp TripBot.h $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
$(OUT)/own/Saves.o: Saves.cpp $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
$(OUT)/own/TrophyTests.o: TrophyTests.cpp $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
$(OUT)/own/RandomPlayer.o: RandomPlayer.cpp $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
$(OUT)/own/ClockReset.o: ClockReset.cpp $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
$(OUT)/own/Mechanics.o: Mechanics.cpp $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
$(OUT)/own/SpecialTests.o: SpecialTests.cpp $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
$(OUT)/own/HeightTests.o: HeightTests.cpp $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
$(OUT)/own/RaceClubTests.o: RaceClubTests.cpp $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
$(OUT)/own/ChestTests.o: ChestTests.cpp $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
$(OUT)/own/SurpriseTests.o: SurpriseTests.cpp $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
$(OUT)/own/RiskTests.o: RiskTests.cpp $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
$(OUT)/own/GapTests.o: GapTests.cpp $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
$(OUT)/own/LongPlay.o: LongPlay.cpp $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
$(OUT)/own/RaceNetPlay.o: RaceNetPlay.cpp $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
$(OUT)/own/ReviewTests.o: ReviewTests.cpp $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
$(OUT)/own/TideSoundTests.o: TideSoundTests.cpp $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
$(OUT)/own/TripMixTests.o: TripMixTests.cpp $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
$(OUT)/own/SoundTape.o: SoundTape.cpp $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -MP -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
ifeq ($(shell uname),Darwin)
# Apple's linker has no --wrap. The files that define those functions get them under the name __real_..., and the wrapped one takes the plain name.
WRAPPED := $(patsubst -Wl$(COMMA)--wrap=%,%,$(filter -Wl$(COMMA)--wrap=%,$(WRAP)))
WRAP := $(foreach s,$(WRAPPED),-Wl,-alias,___wrap_$(s),_$(s)) -Wl,-U,___llvm_profile_write_file
MACREAL := $(foreach n,RoundGame Crowd Arsenal PuffField TowerAct MergedArt PropArt,$(OUT)/game/$(n).o)
$(MACREAL): $(OUT)/game/%.o: $(GAME)/%.cpp $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(GAME_FLAGS) -MMD -MP -MF $(@:.o=.d) -MT $@ -include-pch $(OUT)/game.pch -S $< -o $(@:.o=.s)
	sed -E $(foreach s,$(WRAPPED),-e 's/(^|[^A-Za-z0-9_$$])_$(s)([^A-Za-z0-9_$$]|$$)/\1___real_$(s)\2/g') $(@:.o=.s) > $(@:.o=.real.s) && $(CXX) -c $(@:.o=.real.s) -o $@
endif
-include $(wildcard $(OUT)/game/*.d) $(wildcard $(OUT)/own/*.d)

# One small camera test, no maps or game executable needed. Single threaded:
# on macOS getpid stands in for Linux gettid in the unused platform stub.
.PHONY: arrows
arrows: $(OUT)/arrows
	$(OUT)/arrows
$(OUT)/arrows: tests/EdgeArrows.cpp engine/Core.cpp $(wildcard engine/*.h) $(GAME)/EdgeGuide.h $(GAME)/SeeCar.h $(GAME)/SignRoom.h | $(OUT)/stamp
	$(CXX) $(FLAGS) $(if $(filter Darwin,$(shell uname -s)),-Dgettid=getpid) tests/EdgeArrows.cpp engine/Core.cpp -lz -o $@
