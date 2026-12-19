// Игра в безоконном Chromium: запуск, ввод, скриншоты, счётчики кадров и звуков.
import http from 'node:http';
import fs from 'node:fs';
import { chromium } from 'playwright';

export const W = 1280, H = 720;

// Считаем кадры, звуки и ошибки внутри страницы. Игру это не меняет.
const PROBE = () => {
  const J = (window.__judge = { frames: [], rec: false, sounds: 0 });
  let last = 0; const own = window.requestAnimationFrame.bind(window);
  const tick = (t) => { if (J.rec && last) J.frames.push(t - last); last = t; own(tick); };
  own(tick);
  // Сколько кадров заказала сама игра: если счётчик встал, её цикл умер
  J.loops = 0;
  window.requestAnimationFrame = (f) => { J.loops++; return own(f); };
  for (const n of ['OscillatorNode', 'AudioBufferSourceNode']) {
    const p = window[n]?.prototype; if (!p) continue;
    const owner = Object.prototype.hasOwnProperty.call(p, 'start') ? p : Object.getPrototypeOf(p);
    if (owner.__j) continue;
    const s = owner.start; owner.__j = 1;
    owner.start = function (...a) { J.sounds++; return s.apply(this, a); };
  }
  // Захват мыши ненастоящий: настоящий двигает курсор macOS у человека за компьютером, даже из безоконного браузера.
  let owner = null;
  const fire = (t) => setTimeout(() => document.dispatchEvent(new Event(t, { bubbles: true })), 0);
  const request = function () { if (owner !== this) { owner = this; fire('pointerlockchange'); } return Promise.resolve(); };
  const release = () => { if (owner) { owner = null; fire('pointerlockchange'); } };
  Object.defineProperty(Document.prototype, 'pointerLockElement', { configurable: true, get: () => (owner?.isConnected ? owner : null) });
  Element.prototype.requestPointerLock = request; Document.prototype.exitPointerLock = release;
  for (const k of ['webkitRequestPointerLock', 'mozRequestPointerLock']) if (k in Element.prototype) Element.prototype[k] = request;
  J.release = release;
  const play = HTMLMediaElement.prototype.play;
  HTMLMediaElement.prototype.play = function (...a) { J.sounds++; return play.apply(this, a); };
};

const KEYS = /^(Key[A-Z]|Digit\d|F\d{1,2}|Space|Shift(Left|Right)|Control(Left|Right)|Alt(Left|Right)|Tab|Escape|Enter|Backspace|Arrow(Up|Down|Left|Right)|Minus|Equal|Slash|Backquote|Comma|Period|BracketLeft|BracketRight)$/;
const clamp = (v, a, b) => Math.min(b, Math.max(a, Number(v) || 0));

export class Game {
  constructor(html) { this.html = html; this.errors = []; }

  async open() {
    this.srv = http.createServer((q, r) => {
      if (q.url.split('?')[0] === '/') { r.setHeader('content-type', 'text/html; charset=utf-8'); r.end(this.html); }
      else { r.statusCode = 404; r.end(); }
    });
    await new Promise((ok) => this.srv.listen(0, '127.0.0.1', ok));
    this.url = `http://127.0.0.1:${this.srv.address().port}/`;
    this.browser = await chromium.launch({
      channel: 'chromium', headless: true,
      args: ['--use-angle=metal', '--ignore-gpu-blocklist', '--mute-audio', '--autoplay-policy=no-user-gesture-required'],
    });
    await this.fresh();
  }

  // Чистый профиль: новый мир, без сохранений.
  async fresh() {
    await this.ctx?.close();
    this.ctx = await this.browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
    await this.ctx.addInitScript(PROBE);
    this.page = await this.ctx.newPage();
    this.page.on('pageerror', (e) => this.errors.push(String(e.message).slice(0, 300)));
    this.page.on('console', (m) => { if (m.type() === 'error' && !/favicon|404/.test(m.text())) this.errors.push(m.text().slice(0, 300)); });
    this.page.on('dialog', (d) => d.accept().catch(() => {}));
    await this.page.goto(this.url, { waitUntil: 'load', timeout: 45000 });
    this.mouse = [W / 2, H / 2];
    await this.page.waitForTimeout(3000);
  }

  locked() { return this.page.evaluate(() => !!document.pointerLockElement); }
  sounds() { return this.page.evaluate(() => window.__judge?.sounds ?? 0); }

  // Поворот камеры: при захвате мыши шлём движение, без захвата двигаем курсор по-настоящему.
  async look(dx, dy, ms = 250) {
    const n = Math.max(4, Math.min(60, Math.ceil(Math.max(Math.abs(dx), Math.abs(dy)) / 25), Math.ceil(ms / 16)));
    if (await this.locked()) {
      await this.page.evaluate(async ([dx, dy, n, ms]) => {
        let sx = 0, sy = 0;
        for (let i = 1; i <= n; i++) {
          const mx = Math.round(dx * i / n) - sx, my = Math.round(dy * i / n) - sy; sx += mx; sy += my;
          const o = { bubbles: true, cancelable: true, view: window, movementX: mx, movementY: my, clientX: innerWidth / 2, clientY: innerHeight / 2 };
          const el = document.pointerLockElement || document.body;
          el.dispatchEvent(new PointerEvent('pointermove', { ...o, pointerType: 'mouse' }));
          el.dispatchEvent(new MouseEvent('mousemove', o));
          await new Promise((r) => setTimeout(r, ms / n));
        }
      }, [dx, dy, n, ms]);
    } else {
      const to = [clamp(this.mouse[0] + dx, 2, W - 2), clamp(this.mouse[1] + dy, 2, H - 2)];
      await this.page.mouse.move(...to, { steps: n }); this.mouse = to;
    }
  }

  async shot(file) {
    return this.page.screenshot({ type: 'jpeg', quality: 80, timeout: 20000, ...(file ? { path: file } : {}) });
  }

  /* Шаги:
     {hold:["KeyW"], ms, look:[dx,dy]}  держать клавиши, можно одновременно крутить камерой
     {press:"KeyE"}                     короткое нажатие
     {look:[dx,dy]}                     повернуть камеру (пиксели мыши)
     {click:"left"|"right", ms, at:[x,y]}  клик; at — точка экрана для меню; ms — удержание
     {drag:[x1,y1,x2,y2]}               перетащить в меню
     {wheel:1|-1} {wait:ms} {shot:true} */
  async play(steps, onShot) {
    const t0 = Date.now();
    for (const s of steps) {
      if (Date.now() - t0 > 60000) break;
      const p = this.page, ms = clamp(s.ms ?? 100, 0, 20000);
      const btn = s.click === 'right' ? 'right' : s.click === 'middle' ? 'middle' : 'left';
      const keys = (s.hold ? [].concat(s.hold) : s.press ? [s.press] : []);
      for (const k of keys) if (!KEYS.test(k)) throw new Error(`неизвестная клавиша ${k}; нужны коды вида KeyW, Space, ShiftLeft, Digit1`);
      // Esc при захваченной мыши браузер забирает себе: отпускает мышь, игра нажатия не видит
      if (s.press === 'Escape' && (await this.locked())) { await p.evaluate(() => __judge.release()); await p.waitForTimeout(150); if (s.shot) await onShot?.(); continue; }
      for (const k of keys) await p.keyboard.down(k);
      try {
        if (s.click) {
          if (s.at && !(await this.locked())) { this.mouse = [clamp(s.at[0], 0, W), clamp(s.at[1], 0, H)]; await p.mouse.move(...this.mouse); }
          await p.mouse.down({ button: btn });
        }
        const t = Date.now();
        if (s.look) await this.look(clamp(s.look[0], -6000, 6000), clamp(s.look[1], -3000, 3000), s.hold || s.click ? Math.max(ms, 100) : 300);
        if (keys.length || s.click) await p.waitForTimeout(Math.max(0, ms - (Date.now() - t)));
        if (s.click && s.shotWhile) await onShot?.();
      } finally {
        if (s.click) await p.mouse.up({ button: btn });
        for (const k of keys.reverse()) await p.keyboard.up(k);
      }
      if (s.drag) { const [a, b, c, d] = s.drag; await p.mouse.move(a, b); await p.mouse.down(); await p.mouse.move(c, d, { steps: 8 }); await p.mouse.up(); this.mouse = [c, d]; }
      if (s.wheel) await p.mouse.wheel(0, 100 * Math.sign(s.wheel));
      if (s.wait) await p.waitForTimeout(clamp(s.wait, 0, 20000));
      if (s.shot) await onShot?.();
    }
  }

  async frames(fn) {
    await this.page.evaluate(() => { __judge.frames = []; __judge.rec = true; });
    await fn();
    return this.page.evaluate(() => { __judge.rec = false; return __judge.frames; });
  }

  async close() { await this.browser?.close().catch(() => {}); this.srv?.close(); }
}
