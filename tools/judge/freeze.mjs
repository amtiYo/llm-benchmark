#!/usr/bin/env node
// Поиск зависаний: node tools/judge/freeze.mjs [--runs 2] [--ms 50000] [--jobs 5] A-P3:vendor/slug …
// Случайно копает, ставит блоки, ходит и открывает инвентарь, а после каждого действия смотрит, заказывает ли игра
// новые кадры. Цикл встал и не ожил за 3 секунды, значит игра зависла. Нужен map.json от разведки. Модель не участвует.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { parseArgs } from 'node:util';
import { Game } from './game.mjs';

const { values: o, positionals } = parseArgs({ allowPositionals: true, options: { out: { type: 'string', default: path.join(os.homedir(), 'bench-runs/judge') }, runs: { type: 'string', default: '2' }, ms: { type: 'string', default: '50000' }, jobs: { type: 'string', default: '5' } } });
const rng = (s) => () => ((s = Math.imul(s ^ (s >>> 15), 2246822519) + 0x9e3779b9 | 0) >>> 0) / 4294967296;
const timeout = (p, ms) => Promise.race([p, new Promise((_, no) => setTimeout(() => no(new Error('страница не отвечает')), ms))]);

async function session(dir, html, map, run) {
  const g = new Game(html), rnd = rng(run * 7919), r = (k) => Math.round((rnd() - .5) * 2 * k), last = [], res = { run, frozen: false };
  const alive = async () => { const n = () => timeout(g.page.evaluate(() => __judge.loops), 8000); for (let i = 0, a = await n(); i < 6; i++) { await new Promise((ok) => setTimeout(ok, 500)); if ((await n()) > a) return true; } return false; };
  try {
    await g.open(); const stacks = []; g.page.on('pageerror', (e) => stacks.length < 3 && stacks.push(String(e.stack).slice(0, 400)));
    await g.play(map.start); if (!(await g.locked())) await g.play([{ click: 'left', at: [640, 360], wait: 500 }]);
    if (!(await alive())) return { ...res, skip: 'игра не заказывает кадры сразу после входа, проверка не подходит' };
    const t0 = Date.now(); res.actions = 0;
    while (Date.now() - t0 < +o.ms) {
      const k = rnd(), steps = k < .45 ? [{ look: [r(400), r(250)] }, { click: 'left', ms: 2500, wait: 200 }]
        : k < .8 ? [{ look: [r(900), r(100)] }, { hold: rnd() < .5 ? ['KeyW', 'Space'] : ['KeyW'], ms: 1200 }]
        : k < .88 ? [{ press: 'KeyE', wait: 400 }, { press: 'KeyE', wait: 300 }]
        : [{ press: `Digit${1 + Math.floor(rnd() * 9)}` }, { look: [0, 200] }, { click: 'right', wait: 200 }];
      last.push(steps); if (last.length > 3) last.shift();
      await timeout(g.play(steps), 30000); res.actions++;
      if (!(await g.locked())) await g.play([{ click: 'left', at: [640, 360], wait: 300 }]);
      if (!(await alive())) { res.frozen = true; res.after = Math.round((Date.now() - t0) / 1000); res.last = last; break; }
    }
    res.errors = g.errors.length; res.stacks = stacks;
    await g.shot(path.join(dir, `freeze-${run}.jpg`)).catch(() => {});
  } catch (e) { res.frozen = /не отвечает/.test(e.message); res.fail = e.message.slice(0, 200); } finally { await g.close(); }
  return res;
}

for (const sig of ['SIGTERM', 'SIGINT']) process.on(sig, () => process.exit(1));
const todo = [], results = {};
for (const item of positionals) {
  const [pid, slug] = item.split(/:(.+)/), dir = path.join(o.out, `${pid}--${slug.replaceAll('/', '--')}`), map = JSON.parse(fs.readFileSync(path.join(dir, 'map.json'), 'utf8')), html = fs.readFileSync(path.join(dir, 'game/game.html'), 'utf8');
  results[slug] = { dir, list: [] };
  for (let n = 1; n <= +o.runs; n++) todo.push([n, async () => results[slug].list.push(await session(dir, html, map, n))]);
}
todo.sort((a, b) => a[0] - b[0]);
await Promise.all(Array.from({ length: +o.jobs }, async () => { while (todo.length) await todo.shift()[1](); }));
for (const [slug, { dir, list }] of Object.entries(results)) {
  fs.writeFileSync(path.join(dir, 'freeze.json'), JSON.stringify(list, null, 1)); const bad = list.filter((x) => x.frozen);
  console.log(slug.split('/').pop().padEnd(30), bad.length ? `ЗАВИСЛА ${bad.length} из ${list.length}` : 'не зависала', '| действий', list.map((x) => x.actions ?? 0).join('+'), '| ошибок', list.map((x) => x.errors ?? '?').join('+'), list.map((x) => x.skip || x.fail || x.stacks?.[0]?.split('\n')[0] || '').filter(Boolean).slice(0, 1).join(''));
}
process.exit(0);
