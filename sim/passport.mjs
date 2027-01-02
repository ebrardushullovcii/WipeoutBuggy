// How full is the passport after 5, 20 and 50 hours, for players with different tastes? Use: node sim/passport.mjs
// The passport itself is described in docs/four-modes.md. The hours an achievement takes are estimates of a usual player in that mode, from the counts in
// docs/progression.md, numbers-13.md, road-trip-state.md, tower-defense.md and race-club.md. They are good for comparing tastes, not for a single achievement.
import { readFileSync } from 'node:fs';
const V = Object.fromEntries(readFileSync(new URL('../data/passport.csv', import.meta.url), 'utf8').trim().split(/\r?\n/).slice(1).map(l => l.split(',')).map(([n, v]) => [n, +v]));
// [points, hours in that mode]. 999 for what most people never do.
const LIST = {
	Wipeout: [[5,.2],[5,.3],[5,.3],[5,.5],[5,.6],[5,1],[10,1],[5,1.5],[10,2],[10,2],[10,3],[10,4],[5,4],[10,5],[5,5],[10,6],[10,6],[10,7],[10,8],[10,9],[10,10],[10,11],[10,12],[5,12],[10,12],[10,14],[10,14],[10,16],[10,18],[10,20],[20,22],[10,25],[5,25],[20,28],[20,30],[10,30],[20,32],[20,35],[10,38],[10,40],[10,45],[20,48],[20,60],[20,70],[30,90],[5,999]],
	Survival: [[5,.2],[5,.3],[5,.4],[5,.6],[10,1],[10,1.5],[5,2],[10,3],[10,5],[10,7],[5,8],[10,12],[10,16],[10,22],[10,30],[10,40],[10,60],[15,90]],
	'Tower Defense': [[5,.3],[5,.5],[5,.5],[5,1],[5,1.5],[10,2],[5,3],[10,5],[10,8],[10,12],[10,16],[10,20],[10,28],[10,35],[10,50],[10,80]],
	Races: [[5,.1],[10,.5],[10,.5],[10,1],[10,2],[20,3],[20,5],[20,8],[10,10],[20,12],[20,15],[5,999]],
};
const stamps = p => p <= 5 ? V.TierSmall : p <= 10 ? V.TierPlain : p <= 20 ? V.TierBig : V.TierHuge;
const TASTES = { 'Only Wipeout': { Wipeout: 1 }, 'Only Survival': { Survival: 1 }, 'Only Tower Defense': { 'Tower Defense': 1 }, 'Only Races': { Races: 1 }, 'A bit of everything': { Wipeout: .4, Survival: .25, 'Tower Defense': .2, Races: .15 } };
const at = (taste, hours) => {
	const days = hours / 1.5; // an evening is about an hour and a half
	const won = Object.entries(taste).flatMap(([m, s]) => LIST[m].filter(a => a[1] <= hours * s)).map(a => a[0]);
	const time = Math.floor(hours * 60 / V.MinutesForStamp), first = won.reduce((q, p) => q + stamps(p), 0), today = Math.round(days * .5) * V.TodayStamps; // every second evening has a game of the day in it
	return { time, first, today, achievements: won.length, gifts: Math.min(Math.floor((time + first + today) / V.StampsForPage), V.Gifts) };
};
console.log('Taste'.padEnd(22) + [5, 20, 50].map(h => `${h} hours`.padEnd(40)).join(''));
for (const [n, t] of Object.entries(TASTES)) console.log(n.padEnd(22) + [5, 20, 50].map(h => { const a = at(t, h); return `${a.gifts} gifts (${a.time}+${a.first}+${a.today}), ${a.achievements} achievements`.padEnd(40); }).join(''));
for (const [m, l] of Object.entries(LIST)) console.log(`${m}: ${l.length} achievements, ${l.reduce((q, a) => q + a[0], 0)} points, ${l.reduce((q, a) => q + stamps(a[0]), 0)} stamps`);
