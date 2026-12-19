#!/usr/bin/env node
// Проверка столкновений: node tools/judge/walk.mjs [--out ~/bench-runs/judge] A-P3:vendor/slug …
// Скрипт строит в игре одинаковую комнату со стенами и столбами, ходит по ней настоящими клавишами и каждый кадр
// смотрит, не оказался ли игрок внутри блока, на стене или под полом. Нужен walk.json: как достать позицию и блоки.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { parseArgs } from 'node:util';
import { Game } from './game.mjs';
import { walkBroken } from './rubric.mjs';

const { values: o, positionals } = parseArgs({ allowPositionals: true, options: { out: { type: 'string', default: path.join(os.homedir(), 'bench-runs/judge') }, seed: { type: 'string', default: '7' }, name: { type: 'string', default: 'walk' } } });
const json = (f) => JSON.parse(fs.readFileSync(f, 'utf8'));
const R = 7, H = 5;                              // полуразмер и высота комнаты
const rng = (s) => () => ((s = Math.imul(s ^ (s >>> 15), 2246822519) + 0x9e3779b9 | 0) >>> 0) / 4294967296;

// В странице: window.__w = { pos, move, solid, put }. Здесь комната и запись каждого кадра.
const PAGE = ([R, H]) => {
  const w = window.__w, f = Math.floor;
  const room = () => {
    const [x, y, z] = w.pos().map(f), y0 = y + 8;
    for (let dx = -R; dx <= R; dx++) for (let dz = -R; dz <= R; dz++) {
      const wall = Math.abs(dx) === R || Math.abs(dz) === R, post = Math.abs(dx) === 3 && Math.abs(dz) === 3, bar = dz === -5 && Math.abs(dx) < 3;
      w.put(x + dx, y0 - 1, z + dz, true);
      for (let h = 0; h < H + 2; h++) w.put(x + dx, y0 + h, z + dz, (wall && h < H) || ((post || bar) && h < 2));
    }
    w.room = [x, y0, z]; w.move(x + .5, y0 + .02, z + .5);
  };
  const inside = (x, y, z) => { for (const a of [-.2, .2]) for (const c of [-.2, .2]) for (const b of [.1, .9, 1.6]) if (w.solid(f(x + a), f(y + b), f(z + c))) return true; return false; };
  w.rec = []; w.on = false; w.jump = false; w.where = 'мир';
  const tick = () => { if (w.on) { const [x, y, z] = w.pos(); w.rec.push({ t: performance.now(), x, y, z, in: inside(x, y, z), jump: w.jump, where: w.where }); } requestAnimationFrame(tick); };
  requestAnimationFrame(tick); w.build = room;
};

function verdict(rec, room) {
  const [rx, ry, rz] = room, a = rec.filter((r) => r.where === 'комната'), n = rec.filter((r) => r.where === 'мир');
  const runs = (list, test) => { let c = 0, was = false; for (const r of list) { const is = test(r); if (is && !was) c++; was = is; } return c; };
  const noJump = []; let since = 1e9, prev = 0;  // кадры, когда прыжок точно не виноват в высоте
  for (const r of a) { since = r.jump ? 0 : since + (r.t - prev); prev = r.t; if (since > 1200) noJump.push(r); }
  return {
    frames: rec.length, moved: +a.reduce((s, r, i) => s + (i ? Math.hypot(r.x - a[i - 1].x, r.z - a[i - 1].z) : 0), 0).toFixed(1),
    inBlock: runs(a, (r) => r.in), inBlockFrames: a.filter((r) => r.in).length,
    inBlockWorld: runs(n, (r) => r.in), inBlockWorldFrames: n.filter((r) => r.in).length,
    popped: runs(noJump, (r) => r.y > ry + .3), climbed: runs(a, (r) => r.y > ry + 1.9), maxRise: +Math.max(...a.map((r) => r.y - ry)).toFixed(2),
    escaped: a.some((r) => Math.abs(r.x - rx - .5) > R + .5 || Math.abs(r.z - rz - .5) > R + .5), fell: a.some((r) => r.y < ry - .6),
  };
}

async function walk(item) {
  const [pid, slug] = item.split(/:(.+)/), dir = path.join(o.out, `${pid}--${slug.replaceAll('/', '--')}`), map = json(path.join(dir, 'map.json')), ad = json(path.join(dir, 'walk.json'));
  let html = fs.readFileSync(path.join(dir, 'game/game.html'), 'utf8'); const patch = ad.patch;
  if (patch) { const p = html.split(patch.after); if (p.length !== 2) throw new Error(`${slug}: after встречается ${p.length - 1} раз`); html = p[0] + patch.after + patch.insert + p[1]; }
  const g = new Game(html), rnd = rng(+o.seed);
  try {
    await g.open(); await g.play(map.start); if (!(await g.locked())) { await g.play([{ click: 'left', at: [640, 360] }]); }
    await g.page.waitForTimeout(2500); await g.page.evaluate(ad.js); await g.page.evaluate(PAGE, [R, H]);
    const step = async (jump, turn, ms) => {
      await g.page.evaluate((j) => { __w.jump = j; __w.on = true; }, jump);
      await g.play([{ hold: jump ? ['KeyW', 'Space'] : ['KeyW'], look: [turn, 0], ms }]);
      await g.page.evaluate(() => { __w.jump = false; });
    };
    for (let i = 0; i < 6; i++) await step(i % 2 === 1, (rnd() - .5) * 1600, 1800);
    const room = await g.page.evaluate(() => { __w.on = false; __w.build(); __w.where = 'комната'; return __w.room; });
    await g.page.waitForTimeout(800); await g.shot(path.join(dir, `${o.name}-room.jpg`));
    let shot = false;
    for (let i = 0; i < 22; i++) {
      await step(i % 3 === 2, (rnd() - .5) * (i % 2 ? 2600 : 500), 1500);
      if (!shot && (await g.page.evaluate((y) => __w.rec.some((r) => r.where === 'комната' && (r.in || r.y > y + 1.9)), room[1]))) { shot = true; await g.shot(path.join(dir, `${o.name}-bad.jpg`)); }
    }
    const rec = await g.page.evaluate(() => __w.rec); fs.writeFileSync(path.join(dir, `${o.name}-rec.json`), JSON.stringify(rec));
    const v = verdict(rec, room); fs.writeFileSync(path.join(dir, `${o.name}-result.json`), JSON.stringify(v, null, 1)); return v;
  } finally { await g.close(); }
}

const q = [...positionals]; let bad = 0;
await Promise.all(Array.from({ length: 4 }, async () => { while (q.length) { const it = q.shift(); try { const v = await walk(it); console.log(it.split('/').pop().padEnd(28), walkBroken(v) ? 'СЛОМАНО' : 'ок', JSON.stringify(v)); } catch (e) { bad++; console.log(it, 'ОШИБКА', e.message.slice(0, 300)); } } }));
process.exit(bad ? 1 : 0);
