// The kinds of players we balance for. Every entry is what sim/pool.mjs needs for one round.
// A beginner builds on any square, takes any card and any path, drives slower and notices less. The hunter goes for the strongest pieces that sim/balance.mjs found.
export const KINDS = {
  beginner: {name: 'Beginner', style: 'mixed', skill: 0.1, cruise: 0.62, brain: {anySquare: true, anyLoot: true, blind: true, missesArrows: true}},
  drives: {name: 'Only drives', style: 'car', skill: 0.5, brain: {noTowers: true}},
  rams: {name: 'Only rams, no loot', style: 'car', skill: 0.5, habit: 'rams', chests: false, brain: {noTowers: true}},
  builds: {name: 'Only builds, car parked', style: 'tower', skill: 0.5, chests: false, brain: {parked: true}},
  average: {name: 'Average', style: 'mixed', skill: 0.5, brain: {alarm: 0.5}},
  carfan: {name: 'Average, more driving', style: 'car', skill: 0.5, brain: {alarm: 0.5}},
  builder: {name: 'Average, more building', style: 'tower', skill: 0.5, brain: {alarm: 0.5}},
  good: {name: 'Good', style: 'mixed', skill: 0.85, brain: {aim: 'Any', alarm: 1}},
};
