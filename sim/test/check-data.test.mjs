import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { test } from 'node:test';

function fixture(t) {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'check-data-'));
  t.after(() => fs.rmSync(root, { recursive: true, force: true }));
  const write = (name, contents = '') => {
    const file = path.join(root, name);
    fs.mkdirSync(path.dirname(file), { recursive: true });
    fs.writeFileSync(file, contents);
  };
  // Use the actual CSV reader, skipping the simulation's requirement for a full game.
  write('sim/load.mjs', "export { read } from './reader.mjs'; export function load() {}");
  for (const name of ['check-data.mjs', 'load.mjs', 'car.mjs']) {
    fs.copyFileSync(path.join(import.meta.dirname, '..', name),
      path.join(root, 'sim', name === 'load.mjs' ? 'reader.mjs' : name));
  }
  write('data/loot.csv', 'Name,BaseChance,ChancePerLuck\nCoin,1,0\n');
  write('data/garage_points.csv', 'Name,PerWhat\nFuturePower,1\n');
  write('data/README.md', '`Interval` `Damage` `TurnNotBelow`');
  write('data/towers.csv', 'Name,Ready,DisplayName\nJet,True,Jet\n');
  write('Game/Source/WipeoutBuggy/Stats.cpp', `
    "BaseChance" "ChancePerLuck" "Tower" "Path" "Tier" "Stat" "Ready" "DisplayName" "Value"
    "Interval" "TurnMost"
    // The raw substring check counts overlapping quotes too, as in "Other"Damage"
  `);
  write('art/sound/sounds.csv', 'Name,Folder,Versions,,,,,,,,Group\nramp_ooh,effects,3,,,,,,,,Jet\n');
  write('art/sound/effects/ramp_ooh_01.wav');
  function check(status, ...args) {
    const result = spawnSync(process.execPath, ['sim/check-data.mjs', ...args], { cwd: root, encoding: 'utf8' });
    assert.equal(result.stderr, '');
    assert.equal(result.status, status, result.stdout);
    return result.stdout;
  }
  return { write, check, root };
}

const stats = 'Name,Tower,Path,Tier,Stat\n';

test('race handling values stay within the ranges F1 can display and reset', t => {
  const { write, check } = fixture(t);
  write('data/tower_stats.csv', stats + 'Jet_Base_0_Damage,Jet,Base,0,Damage\n');
  write('data/race_rules.csv', 'Name,Value\nLandingSeconds,1.5\nLandingMinAir,-0.1\nSteeringFast,0.5\nBumperUpgradeHelp,1.2\n');
  const errors = check(1);
  assert.match(errors, /LandingMinAir is -0\.1/);
  assert.match(errors, /SteeringResponse is undefined/);
  assert.match(errors, /BumperUpgradeHelp is 1\.2/);
  assert.doesNotMatch(errors, /LandingSeconds is|SteeringFast is/);
});

const skipped = "\nCouldn't check: which drivers are in the game already, because the list in Challenges.cpp looks different now; which maps are in the game already, because UProfile::InGame in Profile.cpp looks different now; pictures, because art/screens/img/icons isn't there.\n";
const summary = " 1 things aren't finished yet, which is fine. See them with: node sim/check-data.mjs todo\n";

test('default and todo output stay byte-identical', t => {
  const { write, check } = fixture(t);
  write('data/tower_stats.csv', stats + 'Jet_Base_0_Damage,Jet,Base,0,Damage\n');
  write('art/sound/effects/ramp_ooh_02.wav');
  write('art/sound/effects/ramp_ooh_03.wav');
  write('Game/Source/WipeoutBuggy/SoundBoard.cpp', 'Cues() {\n{ "TankHit", { { TEXT("ramp_ooh") } } }\n\t}\nNoise("TankHit");');
  assert.equal(check(0), skipped + '\nAll tables fit together.' + summary);
  assert.equal(check(0, 'todo'), `
1 NOT FINISHED YET, which is fine until they're Ready or in the game

  data/garage_points.csv line 2, FuturePower
    Nothing uses FuturePower yet, neither the game nor the simulation.
    Fix: Build it in and explain it in data/README.md. If it only looks new, check the spelling.
${skipped}
All tables fit together.
`);
});

test('eleven planted mistakes preserve diagnostics, suggestions and filesystem case rules', t => {
  const { write, check, root } = fixture(t);
  write('data/tower_stats.csv', stats + 'Jet_Base_0_Dammage,Jet,Base,0,Dammage\nJet_Base_0_Intervall,Jet,Base,0,Intervall\n');
  write('data/rules.csv', 'Name,Value\nTurnMost,2\nTurnNotBelowx,12\n');
  write('Game/Source/WipeoutBuggy/SoundBoard.cpp', `Cues() {
{ "TankHit", { { TEXT("ramp_oohh"), TEXT("zzz_nothing_like_it") } } }
\t}
Noise("TankHitt");
Noise2D("Qqqqqqqq");
Data.Rule("TurnMostt");
`);
  write('art/sound/effects/ramp_ooh_02.WAV');
  write('art/sound/effects/unlisted.wav');
  const caseSensitive = !fs.existsSync(path.join(root, 'art/sound/effects/ramp_ooh_02.wav'));
  assert.equal(check(1), `
11 MISTAKES

  data/tower_stats.csv line 2, Jet_Base_0_Dammage
    Nothing knows the Stat "Dammage".
    Fix: Did you mean "Damage"?
  data/tower_stats.csv line 3, Jet_Base_0_Intervall
    Nothing knows the Stat "Intervall".
    Fix: Did you mean "Interval"?
  data/rules.csv line 3, TurnNotBelowx
    Nothing knows the name "TurnNotBelowx".
    Fix: Did you mean "TurnNotBelow"?
  Game/Source/WipeoutBuggy/SoundBoard.cpp line 6
    It reads Rule("TurnMostt"), which isn't in data/rules.csv.
    Fix: Did you mean "TurnMost"?
  data/rules.csv line 3, TurnNotBelowx
    No C++ code reads "TurnNotBelowx" from data/rules.csv.
    Fix: Read it in C++, or remove the dead row.
  art/sound/sounds.csv line 2, ramp_ooh
    Files missing in art/sound/effects: ${caseSensitive ? 'ramp_ooh_02.wav, ' : ''}ramp_ooh_03.wav.
    Fix: Make them, or correct Versions.
  art/sound/effects/unlisted.wav
    sounds.csv doesn't list this file, so the game never plays it.
    Fix: Add it to sounds.csv, or raise Versions.
  Game/Source/WipeoutBuggy/SoundBoard.cpp
    It plays "ramp_oohh", which isn't in art/sound/sounds.csv.
    Fix: Did you mean "ramp_ooh"?
  Game/Source/WipeoutBuggy/SoundBoard.cpp
    It plays "zzz_nothing_like_it", which isn't in art/sound/sounds.csv.
    Fix: Add the sound, or play another one.
  Game/Source/WipeoutBuggy/SoundBoard.cpp line 4
    It plays "TankHitt", but SoundBoard.cpp has no sound for that and sounds.csv no such name, so nothing is heard.
    Fix: Did you mean "TankHit"?
  Game/Source/WipeoutBuggy/SoundBoard.cpp line 5
    It plays "Qqqqqqqq", but SoundBoard.cpp has no sound for that and sounds.csv no such name, so nothing is heard.
    Fix: Add it to Cues() in SoundBoard.cpp, or remove the call.
${skipped}
11 to fix.${summary}`);
});

test('cooked maps need grids and an unfamiliar InGame rule warns', t => {
  const { write, check } = fixture(t);
  write('art/sound/effects/ramp_ooh_02.wav');
  write('art/sound/effects/ramp_ooh_03.wav');
  const profile = expr => write('Game/Source/WipeoutBuggy/Profile.cpp',
    'bool UProfile::InGame(FName Kind, FName Name)\n{\nif (Kind == KMap) return ' + expr + ';\n}');
  profile('ADriveMap::Exists(Name)');
  write('data/maps.csv', 'Name,DisplayName\nCoast,Coast\nFuture,Future\n');
  write('Game/Config/DefaultGame.ini', '+MapsToCook=(FilePath="/Game/Maps/Coast")\n;+MapsToCook=(FilePath="/Game/Maps/Future")\n');
  const result = check(1);
  assert.match(result, /ground-coast\.bin\.gz\. It's in the game already/);
  assert.doesNotMatch(result, /ground-future/);
  write('Game/Config/DefaultGame.ini', '');
  assert.match(check(0), /no MapsToCook/);
  profile('Available(Name)');
  assert.match(check(0), /UProfile::InGame in Profile.cpp looks different/);
});

test('sounds that Git ignores may be missing', t => {
  const { write, check } = fixture(t);
  write('art/sound/sounds.csv', 'Name,Folder,Versions,,,,,,,,Group\nramp_ooh,effects,3,,,,,,,,Jet\nmusic_moon_1,music,1,,,,,,,,Music\n');
  write('art/sound/effects/ramp_ooh_02.wav');
  write('art/sound/effects/ramp_ooh_03.wav');
  write('.gitignore', 'art/sound/music/music_moon_*.wav\n');
  assert.doesNotMatch(check(0), /Files missing/);
  write('.gitignore', 'art/sound/music/music_ship_*.wav\n');
  assert.match(check(1), /Files missing in art\/sound\/music: music_moon_1\.wav/);
});
