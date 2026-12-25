import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { test } from 'node:test';
import { pathToFileURL } from 'node:url';
import { gzipSync } from 'node:zlib';

function fixture(t) {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'ground-'));
  t.after(() => fs.rmSync(root, { recursive: true, force: true }));
  const sim = path.join(root, 'sim'), data = path.join(root, 'data');
  fs.mkdirSync(sim);
  fs.mkdirSync(data);
  for (const name of ['fields.mjs', 'check-ground.mjs'])
    fs.copyFileSync(path.join(import.meta.dirname, name), path.join(sim, name));
  fs.writeFileSync(path.join(sim, 'load.mjs'), 'export const load = () => ({map:{Coast:{}},wave_scaling:[]});');
  fs.writeFileSync(path.join(sim, 'game.mjs'), 'export const getMap = () => ({tank:{x:0,y:0}, info:{}, roads:[]});');
  return {sim, data, module: pathToFileURL(path.join(sim, 'fields.mjs'))};
}

test('a shared grid without legacy heights caches fields by its own water stages', async t => {
  const { data, module } = fixture(t);
  const { fieldsFor } = await import(module);
  // One dry cell, with a water change at wave 4.
  const grid = Buffer.alloc(32 + 3 + 2 * 10);
  grid.write('WBGR');
  [1, 1, 1, 100, 0, 0, 2].forEach((v, i) => grid.writeInt32LE(v, 4 + 4*i));
  grid.writeInt16LE(300, 32);
  grid.writeInt32LE(1, 35);
  grid.writeInt32LE(200, 39);
  grid.writeInt32LE(4, 45);
  grid.writeInt32LE(100, 49);
  fs.writeFileSync(path.join(data, 'ground-ship.bin.gz'), gzipSync(grid));
  const map = {tank: {x: 0, y: 0}};
  const read = wave => fieldsFor('Ship', map, wave, 80);
  assert.equal(read(0), read(1));
  assert.equal(read(1).level, 2 - 0.9);
  assert.equal(read(4).level, 1 - 0.9);
  assert.equal(read(1), read(3));
  assert.equal(read(4), read(5));
});

test('ground lookup and example writer use the same precedence without changing shared data', async t => {
  const { sim, data, module } = fixture(t);
  const { Fields } = await import(module);
  const read = () => new Fields('Coast', {tank: {x: 0, y: 0}}, 1, 80);
  const check = (...args) => execFileSync(process.execPath, [path.join(sim, 'check-ground.mjs'), 'Coast', ...args], { encoding: 'utf8' });
  const file = 'ground-coast.bin.gz', shared = path.join(data, file), local = path.join(sim, file);
  const heights = z => fs.writeFileSync(path.join(sim, 'heights-coast.bin.gz'), gzipSync(new Int16Array([1, 1, 2, 0, 0, z])));
  heights(300);
  assert.equal(read().stages, undefined);
  check('write');
  fs.renameSync(local, shared);
  const original = fs.readFileSync(shared);
  heights(500);
  assert.equal(read().z[0], 3);
  assert.match(check(), /from wave 1/);
  check('write');
  assert.deepEqual(fs.readFileSync(shared), original);
  assert.equal(read().z[0], 5);
});

test('the checker validates WBGR and every road that opens during a water stage', t => {
  const { sim, data } = fixture(t);
  const run = (map, status) => {
    const result = spawnSync(process.execPath, [path.join(sim, 'check-ground.mjs'), map], { encoding: 'utf8' });
    assert.equal(result.status, status, result.stdout + result.stderr);
    return result.stderr;
  };
  assert.match(run('Unknown', 2), /Usage: .*Coast/);
  assert.match(run('Coast', 1), /Missing ground-coast/);
  const grid = Buffer.alloc(32 + 3 + 2 * 10);
  const write = () => fs.writeFileSync(path.join(data, 'ground-coast.bin.gz'), gzipSync(grid));
  grid.write('WBGR');
  [2, 1, 1, 100, 0, 0, 2].forEach((v, i) => grid.writeInt32LE(v, 4 + 4 * i));
  write();
  assert.match(run('Coast', 1), /WBGR v1/);
  grid.writeInt32LE(1, 4);
  grid.writeInt32LE(3, 28);
  write();
  assert.match(run('Coast', 1), /file size/);
  grid.writeInt32LE(2, 28);
  grid.writeInt32LE(1, 35);
  grid.writeInt32LE(4, 45);
  grid.writeUInt16LE(65535, 43);
  write();
  fs.writeFileSync(path.join(sim, 'game.mjs'),
    'export const getMap = () => ({info:{WaveMode:"Normal"}, roads:[{id:2, px:[0], py:[0]}]});');
  const opensAt = wave => fs.writeFileSync(path.join(sim, 'load.mjs'),
    'export const load = () => ({map:{Coast:{}}, wave_scaling:[' +
    '{Mode:"Normal",Wave:1,RoadsOpen:1},{Mode:"Normal",Wave:' + wave + ',RoadsOpen:2}]});');
  opensAt(4);
  run('Coast', 0);
  opensAt(3);
  assert.match(run('Coast', 1), /Open road 2 has no walkable path/);
});
