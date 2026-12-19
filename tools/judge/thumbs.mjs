// Снимки игр для тирлиста: начало, после прогулки, копание, инвентарь.
//   node tools/judge/thumbs.mjs <папка> vendor/slug=<id> …
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { Game } from './game.mjs';

const REPO = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const [out, ...todo] = process.argv.slice(2);

// Найти видимую кнопку входа в игру и нажать; до 6 экранов меню подряд.
export async function enter(g) {
  for (let t = 0; t < 6 && !(await g.locked()); t++) {
    if (t === 3) await g.play([{ press: 'Escape' }, { wait: 500 }]); // кнопка входа не работает: пробуем через паузу
    const at = await g.page.evaluate(() => {
      const vis = (e) => {
        const r = e.getBoundingClientRect();
        if (!r.width || e.disabled || getComputedStyle(e).visibility === 'hidden') return false;
        const h = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2);
        return h && (e === h || e.contains(h) || h.contains(e));
      };
      const all = [...document.querySelectorAll('button,[role=button],.btn,.button,[onclick]')].filter(vis);
      for (const re of [/quick play/i, /create/i, /enter|^.{0,3}play|start|begin|resume|continue|click/i, /new|single|survival/i]) {
        const e = all.find((e) => re.test(e.innerText.trim()) && e.innerText.length < 60);
        if (e) { const r = e.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; }
      }
      return null;
    });
    await g.play([{ click: 'left', at: at || [640, 360] }, { wait: 2500 }]);
  }
  return g.locked();
}

async function one(item) {
  const [slug, id] = item.split('='), dir = path.join(out, id); fs.mkdirSync(dir, { recursive: true });
  const g = new Game(fs.readFileSync(path.join(REPO, 'Результаты моделей', `${slug}.html`), 'utf8')); let k = 0;
  const shot = () => g.shot(path.join(dir, `${k++}.jpg`));
  try {
    await g.open(); const ok = await enter(g);
    await g.play([{ wait: 2500 }, { shot: true }, { look: [900, 0] }, { hold: ['KeyW', 'Space'], ms: 7000 }, { shot: true }, { look: [500, 0] }, { hold: ['KeyW', 'Space'], ms: 5000 },
      { look: [0, 380] }, { click: 'left', ms: 1800, shotWhile: true }, { wait: 500 }, { look: [0, -380] }, { press: 'KeyE' }, { wait: 700 }, { shot: true }], shot);
    console.log(slug, ok ? 'ок' : 'не зашёл в игру', k);
  } catch (e) { console.log(slug, 'ошибка', e.message.slice(0, 120)); } finally { await g.close(); }
}
await Promise.all(Array.from({ length: 5 }, async () => { while (todo.length) await one(todo.shift()); }));
process.exit(0);
