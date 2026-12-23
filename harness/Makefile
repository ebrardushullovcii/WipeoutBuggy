# Builds the harness: the game's own C++ on the small engine in engine/. Needs Linux, clang 18 or newer and Python 3.
# make            builds build/play
GAME ?= ../Game/Source/WipeoutBuggy
OUT  ?= build
CXX  := clang++
FLAGS := -std=c++20 -fms-extensions -O2 -g1 -ffp-contract=off -fno-exceptions -fno-math-errno -DWITH_EDITOR=0 -DUE_TEST_WINDOWS=0 -DUE_BUILD_SHIPPING=0 -w -Iengine -I$(OUT)/inc -I$(GAME)
GAMEOBJ := $(patsubst $(GAME)/%.cpp,$(OUT)/game/%.o,$(wildcard $(GAME)/*.cpp))
OWNOBJ  := $(patsubst engine/%.cpp,$(OUT)/engine/%.o,$(wildcard engine/*.cpp)) $(patsubst %.cpp,$(OUT)/own/%.o,$(wildcard *.cpp))

$(OUT)/play: $(GAMEOBJ) $(OWNOBJ) $(OUT)/GameClasses.o
	$(CXX) $^ -lz -lpthread -o $@

$(OUT)/stamp: engine/generate.py $(wildcard $(GAME)/*.h) $(wildcard $(GAME)/*.cpp)
	python3 engine/generate.py $(GAME) $(OUT) && touch $@
$(OUT)/game.pch: $(OUT)/stamp $(wildcard engine/*.h) $(GAME)/WipeoutBuggyPCH.h
	$(CXX) $(FLAGS) -x c++-header $(GAME)/WipeoutBuggyPCH.h -o $@
$(OUT)/game/%.o: $(GAME)/%.cpp $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -MMD -include-pch $(OUT)/game.pch -c $< -o $@
$(OUT)/GameClasses.o: $(OUT)/game.pch
	$(CXX) $(FLAGS) -include-pch $(OUT)/game.pch -c $(OUT)/GameClasses.cpp -o $@
$(OUT)/engine/%.o: engine/%.cpp $(wildcard engine/*.h)
	@mkdir -p $(@D); $(CXX) $(FLAGS) -Wall -c $< -o $@
$(OUT)/own/%.o: %.cpp $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -MMD -include-pch $(OUT)/game.pch -c $< -o $@
# This one reaches into the game's private parts, so it's compiled without the shared header file, which would refuse that.
$(OUT)/own/Rounds.o: Rounds.cpp $(OUT)/game.pch
	@mkdir -p $(@D); $(CXX) $(FLAGS) -fno-access-control -MMD -include $(GAME)/WipeoutBuggyPCH.h -c $< -o $@
-include $(wildcard $(OUT)/game/*.d) $(wildcard $(OUT)/own/*.d)
