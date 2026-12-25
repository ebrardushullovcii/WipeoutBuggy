import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { test } from 'node:test';
import { pathToFileURL } from 'node:url';
import { gzipSync } from 'node:zlib';

test('ground lookup and example writer use the same precedence without changing shared data', async t => {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'ground-'));
  t.after(() => fs.rmSync(root, { recursive: true, force: true }));
  const sim = path.join(root, 'sim'), data = path.join(root, 'data');
  fs.mkdirSync(sim);
  fs.mkdirSync(data);
  for (const name of ['fields.mjs', 'check-ground.mjs'])
    fs.copyFileSync(path.join(import.meta.dirname, name), path.join(sim, name));
  fs.writeFileSync(path.join(sim, 'load.mjs'), 'export const load = () => ({});');
  fs.writeFileSync(path.join(sim, 'game.mjs'), 'export const getMap = () => ({tank:{x:0,y:0}, roads:[]});');
  const { Fields } = await import(pathToFileURL(path.join(sim, 'fields.mjs')));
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
