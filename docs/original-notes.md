# Original notes

Kept for reference. The [game plan](game-plan.md) replaces anything here that disagrees with it.

- [First concept](#first-concept): an AI-written summary of the early talks about the game.
- [Follow-up notes](#follow-up-notes): dictated corrections, word for word.

# First concept

I went back through your original December 14 call and your later requests and feedback on the models and maps. This is the consolidated design, with your decisions kept separate from things we haven't decided yet.

## 1. Overall vision

A stylized 3D game combining arcade driving, tower defense, roguelite progression, and occasional PvE racing. You drive an armed vehicle around a large environment, building and upgrading defenses while protecting bases from enemy waves.

The main inspirations:
- Beach Buggy Racing: arcade driving, vehicle handling, colorful graphics and fun jumps.
- Hill Climb Racing: natural elevation changes, bouncy suspension, hills and terrain that are fun to drive over.
- MegaBonk / Vampire Survivors: enemy drops, randomized upgrades, exploration and endless survival, except you're driving instead of running around.
- Bloons Tower Defense: waves, different tower types and upgrades, followed by optional endless rounds.
- League of Legends: champion-versus-minion aggro behavior.

It's not primarily a racing game. The vehicle is essentially a mobile tower that can move around the battlefield.

## 2. Main gameplay loop
1. Enter a large map with a base to defend.
2. Build towers to protect the different enemy attack routes.
3. Survive waves while driving between threatened areas and helping your defenses.
4. Kill enemies, collect resources and XP, find rare loot and upgrade your towers or vehicle.
5. Complete a set number of mandatory waves to win the defense.
6. Choose whether to continue into endless waves for additional rewards.
7. Travel toward the next base in a PvE driving challenge.
8. Arrive at the next map and begin another tower-defense stage.

The campaign should alternate between defending locations and driving between them, rather than feeling like a series of disconnected arena selections.

## 3. Driving and vehicle combat

You want the car to feel like a mix of Beach Buggy Racing and Hill Climb Racing.
- Arcade handling rather than realistic racing simulation.
- Very hilly, bouncy terrain, with natural changes in height.
- Ramps, high jumps, turbo and vehicle parkour.
- Freedom to jump between enemy lanes, take shortcuts and react to threats across the map.
- Driving skill should genuinely matter, especially during transitions and emergencies.
- Vehicles can attack enemies themselves, including the example you gave of a laser firing from the car.
- Ramming enemies should slow the vehicle down. Simply driving through an entire crowd shouldn't be an automatic way to win.

You also wanted different vehicles to have different benefits, with new cars unlocked through progression. Buggies are the main visual reference, but you specifically asked for motorcycles and other vehicle designs too.

## 4. Tower defense and enemy lanes

The example you gave is a central base being attacked from four directions: north, south, east and west.
- Enemies have defined roads/routes that lead toward the base.
- The player isn't restricted to those roads. You can drive freely through the terrain and jump between routes.
- A minimap or similar tactical overview should show where the biggest threats are so you know which side needs help.
- Different towers serve different purposes.
- Towers can be placed and upgraded during a match.
- You can pause the game at any point to plan construction and upgrades.
- Construction and upgrades take time to complete, creating a management decision rather than everything appearing instantly.
- Changing parts of the terrain was also an idea you mentioned, but the exact mechanics aren't decided.

Enemy aggro

You wanted behavior similar to League of Legends minions interacting with a champion:
- By default, enemies move toward towers and the base.
- If your car intercepts them or gets between them and their target and starts attacking, they can switch their aggression to you.
- This allows the car to deliberately draw enemies away from threatened defenses.

The player should be able to defend a lane using both direct damage and positioning, not just shooting everything.

## 5. Different viable playstyles

This was one of your most important design decisions: the car should be important, but it shouldn't be mandatory as the main source of damage.

Vehicle-heavy build: Invest heavily in the car and its abilities. Towers provide support while you actively fight throughout the map.

Tower-heavy build: Invest most of your resources into building and upgrading towers. You should be able to drive around, observe the battle and help occasionally without needing to personally kill everything.

Hybrid build: Combine vehicle abilities with complementary towers to create useful combos.

You want most maps to support multiple approaches, rather than forcing everyone into one optimal balance of car and tower upgrades.

## 6. Resources, XP and tower upgrades

You described two distinct ways towers can gain upgrades.

Tower-specific XP
- A tower gains its own XP by killing enemies.
- Once its personal XP bar fills, you can click to upgrade it for free.

Player XP
- Kills made by your vehicle earn XP that you can allocate to whichever tower you want.
- You can help a weak tower catch up, or invest heavily into a particularly useful tower.

The decision-making is important. For example, if a tower is already close to earning a free upgrade, spending your player XP on it might be wasteful. Instead, you could let it finish earning that upgrade and then spend your XP on it again for another level, or help a different tower.

Enemies also drop resources used for upgrades. The exact relationship between money, dropped resources, player XP and car upgrades is still open.

## 7. Roguelite loot and exploration
- Enemies occasionally drop rare loot boxes.
- Opening one can offer three randomized upgrade choices, similar to the Vampire Survivors-style reward system you described.
- Rare rewards can also spawn throughout the map, away from the main enemy routes.
- Some should require a detour, a big ramp jump or a particular route to reach.
- You must decide whether it's worth temporarily abandoning a lane to collect the reward.

The point is to make exploration a tactical risk. If you go southwest to collect a rare reward, you might not get back in time to stop enemies attacking from the northeast.

## 8. Waves, victory and endless survival

Your Bloons-inspired idea was to have a number of mandatory waves, possibly around 15 per map, though that wasn't a fixed number.
- Upgrade your towers and vehicle between/during waves.
- Completing the mandatory waves means you've won that defense.
- You can then keep playing infinitely until you lose or choose to move onward.
- Surviving additional waves earns extra points.
- Points can unlock new towers and vehicles, each with different benefits.

You also wanted a mode specifically testing how long you can survive using just your vehicle. This may be its own game mode, or a variation of endless survival; you hadn't settled on which.

## 9. PvE racing and travel between bases

After completing a defense, instead of teleporting or simply selecting another map, you drive to the next location.

This is where the game becomes more like a racing game.
- Sometimes the next base is already under attack, and you need to reach it before its health reaches zero.
- Other stages could have a time limit.
- Some enemies try to attack your vehicle, block you or slow you down.
- Other enemies are racing toward the same base rather than directly attacking you.
- You can attack, tag, slow them down or knock them off their route so you get there first.
- The route should have a recognizable track, but not be rigidly linear. You can find better paths, but shouldn't be able to skip essentially the entire stage.
- Arriving early could preserve more of the next base's health or earn extra coins.
- When you arrive, the next proper tower-defense round begins.

So the transition is a meaningful playable stage, not merely a loading screen.

## 10. Map design and terrain

Your later feedback was very specific:
- Big maps, with enough space to make driving and vehicle parkour worthwhile.
- Natural hills, slopes, valleys, ridges and varied terrain rather than a flat map covered with artificial ramps.
- Ramps can complement the terrain, but should not substitute for it.
- Roads for enemies and alternative routes for the player.
- Towers should be visually huge relative to the vehicles. You suggested roughly seven times the car's size.
- You weren't particularly attached to a beach setting. A beach can be part of a map, but shouldn't dominate every environment.
- Maps should feel physically connected.
- Each map should have a recognizable exit toward the next area, such as a locked bridge that opens after the defense is won.
- You asked for enemies and ships that transport them into the map.

You also wanted map previews from multiple angles, including close-up ground-level views, because one distant aerial screenshot made it difficult to judge whether the terrain actually felt hilly.

## 11. Art direction

You want the visual feel of Beach Buggy Racing, updated with better graphics.
- Colorful, stylized 3D environments and vehicles.
- Proper recognizable off-road buggy silhouettes, not basic blocky Lego-like shapes.
- A variety of vehicle designs, motorcycles, large towers and ramps.
- Maps need to look interesting from the driver's perspective, not merely from above.
- Enemies were initially zombies, but you left open the possibility of choosing a different enemy theme.

You mentioned Unreal Engine 5 as your likely engine choice, although you hadn't committed to it. Blender would be used for creating the assets.

## 12. Models and maps we already made

These were visual prototypes I made based on your requests, not mechanics you've committed to or a playable game.
- Tidehopper #27: chunky arcade buggy with an open roll cage, large tires and detailed suspension. You liked this much more than the initial primitive model.
- Vehicle and defense asset pack: 5 cars, 4 motorcycles, 5 ramps and 6 towers, 20 new assets altogether.
- Saltbreak Coast: approximately 1.86 × 1.63 km coastal environment with a safe outer road and optional stunt shortcuts. You found it too flat.
- Saltbreak Highlands: revised map with pine ridges, red-dirt hills, canyon switchbacks, coastal access and a large elevation change. Northgate is a locked bridge leading toward the next map.
- Drift Fleet: four enemy prototypes and three transport ships, with a staged landing where enemies leave a ship at Low Tide and head toward the lighthouse.

The Blender files and models were created, but the driving physics, AI, tower defense, collisions, live level transitions and gameplay have not been implemented in Unreal.

## 13. Decisions still open

These aren't missing details; they're things you genuinely hadn't decided:
- Final game name and exact enemy theme.
- Whether the game is single-player only or might eventually support co-op.
- Exact wave numbers, enemy variety and tower/vehicle upgrade trees.
- Whether attacks are automatic, manual or a mixture.
- Car health, repair, death and respawn mechanics.
- Exact resource economy and persistent progression.
- How to change terrain, if we include that feature.
- Whether car-only survival is separate or integrated into endless mode.
- How optional endless mode ends without negatively affecting the next campaign stage.

My take on the defining idea: The fun should come from being torn between three things: defending a lane, managing your towers, and taking a risky driving detour for a reward. If that decision feels exciting, the driving and tower-defense halves will reinforce each other instead of feeling like two unrelated games.

# Follow-up notes

So, for losing, it's a tower defense. So, whenever your main base gets destroyed, so if like certain amount of a certain amount of damage is taken to it, then that's how the losing works. Building is basically a pause button where you can pause and build stuff buildings were basically just have like, you know, the classic tower defense. So there's squares, I can put buildings on, and then I can upgrade those buildings, and yeah, that's basically it. And you're basically just going to pause the game. It goes like into 3rd person, not 3rd person, like Eagles eye view or something. And then from that ego side view, you can just click your towers, build them, upgrade them, whatever you need. And yeah, the wind is whenever you clear all the waves, and yeah, the endless mode is just for extra stuff, so there's nothing extra. Yeah, that's what I meant, more in hidesight, because with, we can go too far, unless we do, like, upgrades where towers get mixed together, and they become, like, larger and take more spaces and stuff, or maybe we can just experiment with powers that are just bigger and take more space, but can do more things, you know? Then, or are mandatory for some reason or whatever. So we should experiment with all of those.... For the changing terrain, I just meant more like some places will be, more rocky, some will be more beachy, some will be more muddy, and that will affect how the car drives as well. And yeah, that's, that's about it, but then again, don't forget the car driving side of it. I want it to be like a roguelike, meaning you can take damage. If the towers aren't being focused, but you are. And then if you take too much damage, you can lose as well, not just the towers. And also, it should be pretty important that the upgrades that I get for the car are actually new upgrades that do, like, big things. They're not just small, more bullets or whatever. I want them to actually feel like at the endgame, you have to do a level of like items like vampire survivors or megabunk or something like that. And Megabunk is a big inspiration to this. Just now I'm doing it with a buggy car because those are fun. So yeah, I think Megabank, vampire survivors, but there's also towers you can operate in the maps and, You ride buggy so, yeah, with all this that I said here, does that clear out some things? Do you have any more questions? Can you just put things out again so maybe I can remember something? I don't know. That's like where I am with this. I basically want it to be like a turn base. I should have a lot of enemies, but I'm not confident what the theme of the enemies should be. I haven't decided on that yet. I don't know, I was thinking like either something fun, like having them be surfers or something, but then I don't know what they're attacking, so I don't know what my base should be. But yeah, come up with some things and ask me some questions on things that aren't clear, or that I haven't thought about yet, or you just thought about, etc. Etc.
