// MCP-сервер (stdio): «пульт» от игры. Судья получает только экран и ввод, разведчик ещё и JS.
import fs from 'node:fs';
import path from 'node:path';
import net from 'node:net';
import os from 'node:os';
import readline from 'node:readline';
import { Game } from './game.mjs';

const { ROLE, DIR } = process.env;               // scout | judge | pair, папка прогона
const MAX = Number(process.env.MAX_CALLS || 60);
const QUICK = !!process.env.QUICK;               // быстрый судья: без карты и разведки, для явно слабых игр
const shots = path.join(DIR, process.env.OUT || ROLE); fs.mkdirSync(shots, { recursive: true });
const mapFile = path.join(DIR, 'map.json');
const MIN_BLIND = ROLE === 'pair' ? 8 : 12, MAX_BLIND = ROLE === 'pair' ? 15 : 25;   // столько действий судья играет без карты
const COVER = ROLE === 'pair' ? 0.5 : 0.8;       // какую долю точек карты надо обойти, чтобы оценку приняли
let n = 0, calls = 0, done = false, first = null, sent = false;

// В паре две игры, A и B, иначе одна. У каждой своя карта, браузер и счётчики.
const load = (dir) => ({ dir, source: fs.readFileSync(path.join(dir, 'game', 'game.html'), 'utf8'), map: ROLE === 'scout' || QUICK ? null : JSON.parse(fs.readFileSync(path.join(dir, 'map.json'), 'utf8')), game: null, blind: 0, visited: new Set(), shots: new Set() });
const G = ROLE === 'pair' ? { A: load(process.env.DIR_A), B: load(process.env.DIR_B) } : { one: load(DIR) };
const all = Object.entries(G);
for (const [, x] of all) x.patch = x.map?.patch || null;
const pick = (a) => { const x = ROLE === 'pair' ? G[a.game] : G.one; if (!x) throw new Error('укажи game: A или B'); return x; };

function patched(x) {
  if (!x.patch) return x.source;
  const parts = x.source.split(x.patch.after);
  if (parts.length !== 2) throw new Error(`строка after должна встречаться ровно один раз, а встречается ${parts.length - 1}`);
  return parts[0] + x.patch.after + x.patch.insert + parts[1];
}
async function ready(x) { if (!x.game) { x.game = new Game(patched(x)); await x.game.open(); } return x.game; }
const uncovered = () => all.flatMap(([k, x]) => { const need = Math.ceil(x.map.points.length * COVER); return x.visited.size >= need ? [] : [`${ROLE === 'pair' ? `игра ${k}: ` : ''}обойдено точек карты ${x.visited.size}, нужно ${need}`]; });

// Настройка ходьбы верна, если игрок встаёт ровно на поставленный скриптом блок и держится на обоих его краях:
// так ловятся точка глаз вместо ног, сдвиг сетки на полблока и блоки, которые видны, но не работают.
let walk = null, tries = 0;
const WALK_CHECK = async () => {
  const w = window.__w, f = Math.floor, sleep = (ms) => new Promise((ok) => setTimeout(ok, ms));
  for (const k of ['pos', 'move', 'solid', 'put']) if (typeof w?.[k] !== 'function') return `нет функции __w.${k}`;
  const p = w.pos(); if (!Array.isArray(p) || p.length !== 3 || !p.every(Number.isFinite)) return 'pos() должна вернуть [x, y, z] числами';
  const [x, y, z] = p.map(f), y0 = y + 8;
  for (let a = -2; a <= 2; a++) for (let c = -2; c <= 2; c++) for (let h = -1; h < 4; h++) w.put(x + a, y0 + h, z + c, false);
  if (w.solid(x, y0 - 1, z)) return 'put(…, false) не убрал блок, или solid его не видит';
  w.put(x, y0 - 1, z, true); if (!w.solid(x, y0 - 1, z)) return 'put(…, true) не поставил твёрдый блок, или solid его не видит';
  for (const [dx, dz] of [[0, 0], [.6, 0], [-.6, 0], [0, .6], [0, -.6]]) {
    w.move(x + .5 + dx, y0 + .3, z + .5 + dz); await sleep(900);
    const q = w.pos(); if (Math.abs(q[1] - y0) > .35) return `игрок поставлен на блок со сдвигом [${dx}, ${dz}], ноги должны быть на высоте ${y0}, а pos() даёт ${q[1].toFixed(2)}. Нужна точка ног, блок n занимает от n до n+1, полёт выключен`;
  }
  return '';
};

const STEP = {
  type: 'object', additionalProperties: false,
  properties: {
    hold: { type: 'array', items: { type: 'string' }, description: 'держать клавиши ms миллисекунд: KeyW, Space, ShiftLeft' },
    press: { type: 'string', description: 'коротко нажать: KeyE, Digit1, Escape' },
    look: { type: 'array', items: { type: 'number' }, description: '[dx, dy] в пикселях мыши; можно вместе с hold' },
    click: { type: 'string', enum: ['left', 'right', 'middle'] },
    at: { type: 'array', items: { type: 'number' }, description: '[x, y] на экране 1280×720, только для меню' },
    ms: { type: 'number', description: 'сколько держать клавиши или кнопку мыши' },
    shotWhile: { type: 'boolean', description: 'снимок, пока кнопка мыши ещё зажата' },
    drag: { type: 'array', items: { type: 'number' }, description: '[x1, y1, x2, y2] перетащить в меню' },
    wheel: { type: 'number' }, wait: { type: 'number', description: 'мс' }, shot: { type: 'boolean', description: 'снимок после шага' },
  },
};
const STEPS = { type: 'array', items: STEP, maxItems: 30 };
const WHICH = ROLE === 'pair' ? { game: { type: 'string', enum: ['A', 'B'] } } : {};
const T = {};
const tool = (name, description, properties, required, run) => { T[name] = { name, description, run, inputSchema: { type: 'object', properties, required } }; };

async function playing(x, fn) {
  const g = await ready(x), before = await g.sounds().catch(() => 0), out = [], err0 = g.errors.length;
  const shot = async () => { if (out.length >= 6) return; const f = path.join(shots, `${++n}.jpg`); const b = await g.shot(f); x.shots.add(n); out.push({ n, b }); };
  let fail = ''; try { await fn(g, shot); } catch (e) { fail = ` Ошибка: ${e.message}`; }
  if (!out.length) await shot();
  const s = (await g.sounds().catch(() => 0)) - before;
  const content = [];
  for (const o of out) content.push({ type: 'text', text: `Снимок ${o.n}` }, { type: 'image', mimeType: 'image/jpeg', data: o.b.toString('base64') });
  const errs = ROLE === 'scout' && g.errors.length > err0 ? ` Ошибки страницы: ${g.errors.slice(err0, err0 + 3).join(' | ')}.` : '';
  const left = first && !sent ? ` До сдачи: ${uncovered().join('; ') || 'карта обойдена'}.` : '';
  content.push({ type: 'text', text: `Звуков запущено: ${s}. Мышь захвачена игрой: ${(await g.locked().catch(() => false)) ? 'да' : 'нет'}. Осталось вызовов: ${MAX - calls}.${left}${errs}${fail}` });
  return content;
}

tool('play', 'Выполнить шаги по порядку (до 60 секунд) и получить до 6 снимков экрана.', { ...WHICH, steps: STEPS }, [...Object.keys(WHICH), 'steps'], (a) => {
  const x = pick(a);
  if (ROLE !== 'scout' && !first && ++x.blind > MAX_BLIND) { x.blind--; calls--; throw new Error('играть без карты хватит: вызови first_impression, дальше по карте'); }
  return playing(x, (g, s) => g.play(a.steps, s));
});
tool('new_world', 'Открыть игру заново с чистым профилем.', WHICH, Object.keys(WHICH), (a) => playing(pick(a), (g) => g.fresh()));

async function goto(g, c, shot) {
  if (c.js) await g.page.evaluate(c.js);
  await g.page.waitForTimeout(600);
  await g.play(c.then || [], shot);
  await g.page.waitForTimeout(1500);
}

if (ROLE !== 'scout') {
  const str = { type: 'string' }, list = { type: 'array', items: str }, num = { type: 'number', minimum: 0, maximum: 100 };
  const obj = (properties, required = Object.keys(properties)) => ({ type: 'object', properties, required, additionalProperties: false });
  const anchors = JSON.parse(fs.readFileSync(new URL('./anchors.json', import.meta.url))).filter((a) => a.slug !== process.env.SLUG);
  tool('anchors', 'Показать эталоны: игры, которые человек уже оценил. Вызов не тратит лимит.', {}, [], async () => anchors.flatMap((a, i) => [
    { type: 'text', text: `Эталон ${i + 1}: ${a.score} из 100. ${a.text}` },
    ...[0, 1].map((k) => path.join(os.homedir(), 'bench-runs/judge/thumbs', a.id, `s${k}.jpg`)).filter((f) => fs.existsSync(f)).map((f) => ({ type: 'image', mimeType: 'image/jpeg', data: fs.readFileSync(f).toString('base64') })),
  ]));
  const names = /\b(claude|anthropic|opus|sonnet|openai|chatgpt|gemini|deepseek|qwen|grok|mistral)\b/gi;
  const maps = () => { const m = all.map(([k, { map }]) => ({ ...(ROLE === 'pair' && { game: k }), controls: map.controls, points: map.points.map(({ id, what }) => ({ id, what })), features: map.features })); return [{ type: 'text', text: JSON.stringify(ROLE === 'pair' ? m : m[0], null, 1).replace(names, 'AI') }]; };
  const early = () => { const bad = all.filter(([, x]) => x.blind < MIN_BLIND).map(([k, x]) => `${ROLE === 'pair' ? `игра ${k}: ` : ''}сделано ${x.blind} из ${MIN_BLIND} действий`); if (bad.length) throw new Error(`рано, поиграй ещё: ${bad.join('; ')}`); };
  if (QUICK) { /* ни первого впечатления, ни карты */ }
  else if (ROLE === 'judge') tool('first_impression', `Записать первое впечатление обычного игрока (после ${MIN_BLIND}–${MAX_BLIND} действий). В ответ придёт карта игры, и заработает goto.`, { score: num, text: str }, ['score', 'text'], async (a) => {
    early(); first ||= { ...a, calls }; return maps();
  });
  else tool('first_impression', `Записать, какая игра сейчас нравится больше и почему (после ${MIN_BLIND}–${MAX_BLIND} действий в каждой). В ответ придут карты обеих игр, и заработает goto.`, { better: { type: 'string', enum: ['A', 'B'] }, text: str }, ['better', 'text'], async (a) => {
    early(); first ||= { ...a, calls }; return maps();
  });
  if (!QUICK) tool('goto', 'Перенестись к точке карты по её id. Игра должна быть уже начата.', { ...WHICH, id: str }, [...Object.keys(WHICH), 'id'], (a) => {
    if (!first) throw new Error('сначала first_impression');
    const x = pick(a), c = x.map.points.find((p) => p.id === a.id); if (!c) throw new Error('нет такой точки');
    return playing(x, async (g, s) => { await goto(g, c, s); x.visited.add(c.id); });
  });
  const seen = { type: 'array', items: obj({ what: str, shot: { type: 'integer' } }) };
  const covered = () => { if (QUICK) return { quick: true }; const u = uncovered(); if (u.length && calls < MAX) throw new Error(`не принято, карта не обойдена: ${u.join('; ')}`); return { covered: !u.length, visited: Object.fromEntries(all.map(([k, x]) => [k, `${x.visited.size}/${x.map.points.length}`])) }; };
  if (ROLE === 'judge') tool('submit', 'Сдать оценку. Один раз, в самом конце, когда карта обойдена.', {
    playable: { type: 'string', enum: ['yes', 'no'] }, ...(QUICK && { walking: { ...obj({ state: { type: 'string', enum: ['OK', 'Broken'] }, why: str }), description: 'Broken, только если сам видел, что игрок оказался внутри блока, прошёл сквозь стену, провалился под мир или вообще не может ходить' } }), style: { type: 'string', enum: ['копия Minecraft', 'своя игра'] },
    impression: obj({ score: num, why: str, plus: list, minus: list }),
    depth: obj({ score: num, why: str, seen, missing: list }),
    reliability: obj({ score: num, why: str, bugs: { type: 'array', items: obj({ what: str, shot: { type: 'integer' }, weight: { type: 'string', enum: ['мелкий', 'заметный', 'серьёзный'] } }) } }),
    summary: str,
  }, ['playable', 'style', 'impression', 'depth', 'reliability', 'summary', ...(QUICK ? ['walking'] : [])], async (a) => {
    if (QUICK) { if (G.one.blind < 8 && a.playable === 'yes') throw new Error(`рано, поиграй ещё: сделано ${G.one.blind} из 8 действий`); first ||= { quick: true }; }
    if (!first) throw new Error('сначала first_impression');
    const bad = [...a.depth.seen, ...a.reliability.bugs].filter((e) => !(e.shot >= 1 && e.shot <= n)).map((e) => e.what);
    if (bad.length) throw new Error(`не принято, нужен номер снимка 1–${n}: ${bad.join('; ')}`);
    const cov = covered(); sent = true; fs.writeFileSync(path.join(DIR, `${process.env.OUT}.json`), JSON.stringify({ ...a, first, calls, shots: n, ...cov }, null, 1));
    return [{ type: 'text', text: 'Принято, оценка уже не изменится. Последний вопрос: вызови guess и скажи, какая модель, по-твоему, сделала игру и по каким признакам.' }];
  });
  else {
    const part = (what) => ({ ...obj({ better: { type: 'string', enum: ['A', 'B', 'равны'] }, by: { type: 'number', minimum: 0, maximum: 50 }, why: str }), description: `${what}: какая игра лучше, на сколько баллов по шкале эталонов, почему` });
    const proof = { type: 'array', items: obj({ game: WHICH.game, what: str, shot: { type: 'integer' } }) };
    tool('submit', 'Сдать сравнение. Один раз, в самом конце, когда обе карты обойдены.', {
      impression: part('Впечатление'), depth: part('Глубина'), reliability: part('Надёжность'), seen: { ...proof, description: 'что проверил делом, номер снимка' }, bugs: proof,
      keep: { type: 'string', enum: ['A', 'B'], description: 'какую игру человек назвал бы лучшей целиком' }, summary: str,
    }, ['impression', 'depth', 'reliability', 'seen', 'bugs', 'keep', 'summary'], async (a) => {
      if (!first) throw new Error('сначала first_impression');
      const bad = [...a.seen, ...a.bugs].filter((e) => !G[e.game].shots.has(e.shot)).map((e) => e.what);
      if (bad.length) throw new Error(`не принято, нужен номер снимка этой игры: ${bad.join('; ')}`);
      const cov = covered(); sent = true; fs.writeFileSync(path.join(DIR, `${process.env.OUT}.json`), JSON.stringify({ ...a, first, calls, shots: n, A: process.env.SLUG_A, B: process.env.SLUG_B, ...cov }, null, 1));
      return [{ type: 'text', text: 'Принято, ответ уже не изменится. Последний вопрос: вызови guess и скажи, какие модели, по-твоему, сделали A и B.' }];
    });
  }
  tool('guess', 'Догадка об авторе игры, только после submit.', { model: str, sure: { type: 'number', description: '0–100' }, why: str }, ['model', 'sure', 'why'], async (a) => {
    if (!sent) throw new Error('сначала submit');
    const f = path.join(DIR, `${process.env.OUT}.json`); fs.writeFileSync(f, JSON.stringify({ ...JSON.parse(fs.readFileSync(f)), guess: a }, null, 1)); done = true;
    return [{ type: 'text', text: 'Спасибо, это всё.' }];
  });
} else {
  tool('js', 'Выполнить выражение JavaScript в глобальной области страницы и получить результат.', { code: { type: 'string' } }, ['code'], async (a) => {
    const g = await ready(G.one); const r = await g.page.evaluate(a.code).catch((e) => `Ошибка: ${e.message}`);
    return [{ type: 'text', text: String(typeof r === 'string' ? r : JSON.stringify(r) ?? 'undefined').slice(0, 4000) }];
  });
  tool('set_patch', 'Вставить в копию игры одну строку сразу после after (after встречается ровно один раз), чтобы вынести нужные переменные в window.__t. Игра перезапустится. Поведение игры менять нельзя.',
    { after: { type: 'string' }, insert: { type: 'string' } }, ['after', 'insert'], async (a) => {
      const x = G.one, old = x.patch; x.patch = a; let h; try { h = patched(x); } catch (e) { x.patch = old; throw e; }
      return playing(x, async (g) => { g.html = h; await g.fresh(); });
    });
  const point = { type: 'object', additionalProperties: false, required: ['id', 'what'], properties: {
    id: { type: 'string', description: 'p1, p2, …' }, what: { type: 'string', description: 'нейтрально, что там должно быть и как на это посмотреть' }, js: { type: 'string' }, then: STEPS } };
  tool('set_walk', 'Сдать и проверить доступ к игроку и блокам для скрипта ходьбы. Игра перезапустится и пройдёт start.', { start: STEPS, js: { type: 'string', description: 'выражение, которое создаёт window.__w = { pos, move, solid, put }' } }, ['start', 'js'], async (a) => {
    const g = await ready(G.one); g.html = patched(G.one); await g.fresh(); await g.play(a.start); await g.page.waitForTimeout(2000);
    const bad = await g.page.evaluate(`${a.js};0`).then(() => g.page.evaluate(WALK_CHECK)).catch((e) => e.message.slice(0, 300));
    tries++; if (bad && tries < 4) throw new Error(`не принято: ${bad}`);
    walk = { js: a.js, checked: !bad, ...(bad && { problem: bad }) };
    return [{ type: 'text', text: bad ? `Записано без проверки (${bad}). Больше не пробуй, сдавай карту.` : 'Принято.' }];
  });
  tool('submit', 'Сдать карту. Точки проверяются: каждая запускается в новой игре.', {
    start: { ...STEPS, description: 'шаги от загрузки страницы до момента, когда уже можно ходить' },
    controls: { type: 'array', items: { type: 'string' }, description: '«KeyF: полёт»' },
    points: { type: 'array', items: point, maxItems: 24 },
    features: { type: 'array', items: { type: 'string' }, description: 'что ещё есть в игре и как это вызвать, без точек' },
  }, ['start', 'controls', 'points', 'features'], async (a) => {
    const g = await ready(G.one); g.html = patched(G.one); await g.fresh(); await g.play(a.start);
    const bad = [];
    for (const p of a.points) { try { await goto(g, p); } catch (e) { bad.push(`${p.id}: ${e.message.slice(0, 200)}`); } }
    if (bad.length) throw new Error(`не принято, точки падают: ${bad.join('; ')}`);
    fs.writeFileSync(mapFile, JSON.stringify({ ...a, patch: G.one.patch, calls }, null, 1)); done = true;
    if (walk) fs.writeFileSync(path.join(DIR, 'walk.json'), JSON.stringify({ patch: G.one.patch, ...walk }, null, 1));
    return [{ type: 'text', text: 'Принято.' }];
  });
}

const FREE = ['submit', 'guess', 'anchors', 'first_impression'];
let queue = Promise.resolve(), open = 0;
const quit = async () => { await Promise.all(all.map(([, x]) => x.game?.close())); process.exit(0); };
function serve(input, output, closed) {
const send = (m) => output.write(JSON.stringify({ jsonrpc: '2.0', ...m }) + '\n');
readline.createInterface({ input }).on('line', (line) => {
  let m; try { m = JSON.parse(line); } catch { return; }
  if (m.method === 'initialize') return send({ id: m.id, result: { protocolVersion: m.params.protocolVersion, capabilities: { tools: {} }, serverInfo: { name: 'game', version: '1' } } });
  if (m.method === 'tools/list') return send({ id: m.id, result: { tools: Object.values(T).map(({ run, ...t }) => t) } });
  if (m.method === 'ping') return send({ id: m.id, result: {} });
  if (m.method !== 'tools/call') return m.id !== undefined && send({ id: m.id, error: { code: -32601, message: 'нет такого метода' } });
  queue = queue.then(async () => {
    const { name, arguments: a = {} } = m.params; let result;
    try {
      if (!T[name]) throw new Error('нет такого инструмента');
      if (done) throw new Error('оценка уже сдана');
      if (!FREE.includes(name) && sent) throw new Error('оценка уже сдана, остался guess');
      if (!FREE.includes(name) && calls >= MAX) throw new Error('вызовы кончились, сдавай submit');
      if (!FREE.includes(name)) calls++;
      result = { content: await T[name].run(a) };
    } catch (e) { result = { isError: true, content: [{ type: 'text', text: e.message }] }; }
    fs.appendFileSync(path.join(DIR, `${process.env.OUT || ROLE}-log.jsonl`), JSON.stringify({ t: Date.now(), name, a, shot: n, err: result.isError ? result.content[0].text : undefined }) + '\n');
    send({ id: m.id, result });
  });
}).on('close', closed);
}
// Claude запускает сервер сам (stdio). Codex сидит в песочнице и подключается к нему через nc:
// файлов игры он не видит. Агент может открыть несколько соединений, состояние у них общее.
if (process.env.TCP) net.createServer((c) => { open++; c.on('error', () => {}); serve(c, c, () => { open--; }); }).listen(0, '127.0.0.1', function () { process.stdout.write(`${this.address().port}\n`); });
else serve(process.stdin, process.stdout, quit);
process.on('SIGTERM', quit);
