// MCP-сервер (stdio): «пульт» от игры. Судья получает только экран и ввод, разведчик ещё и JS.
import fs from 'node:fs';
import path from 'node:path';
import net from 'node:net';
import os from 'node:os';
import readline from 'node:readline';
import { Game } from './game.mjs';

const { ROLE, DIR } = process.env;               // scout | judge, папка прогона
const MAX = Number(process.env.MAX_CALLS || 60);
const shots = path.join(DIR, process.env.OUT || ROLE); fs.mkdirSync(shots, { recursive: true });
const mapFile = path.join(DIR, 'map.json');
const map = ROLE === 'judge' ? JSON.parse(fs.readFileSync(mapFile, 'utf8')) : null;
const source = fs.readFileSync(path.join(DIR, 'game', 'game.html'), 'utf8');
const MIN_BLIND = 12;                            // столько действий судья играет без карты
let patch = map?.patch || null, game = null, n = 0, calls = 0, done = false, first = null, sent = false;

function patched() {
  if (!patch) return source;
  const parts = source.split(patch.after);
  if (parts.length !== 2) throw new Error(`строка after должна встречаться ровно один раз, а встречается ${parts.length - 1}`);
  return parts[0] + patch.after + patch.insert + parts[1];
}
async function ready() { if (!game) { game = new Game(patched()); await game.open(); } return game; }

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
const T = {};
const tool = (name, description, properties, required, run) => { T[name] = { name, description, run, inputSchema: { type: 'object', properties, required } }; };

async function playing(fn) {
  const g = await ready(), before = await g.sounds().catch(() => 0), out = [], err0 = g.errors.length;
  const shot = async () => { if (out.length >= 6) return; const f = path.join(shots, `${++n}.jpg`); const b = await g.shot(f); out.push({ n, b }); };
  let fail = ''; try { await fn(g, shot); } catch (e) { fail = ` Ошибка: ${e.message}`; }
  if (!out.length) await shot();
  const s = (await g.sounds().catch(() => 0)) - before;
  const content = [];
  for (const o of out) content.push({ type: 'text', text: `Снимок ${o.n}` }, { type: 'image', mimeType: 'image/jpeg', data: o.b.toString('base64') });
  const errs = ROLE === 'scout' && g.errors.length > err0 ? ` Ошибки страницы: ${g.errors.slice(err0, err0 + 3).join(' | ')}.` : '';
  content.push({ type: 'text', text: `Звуков запущено: ${s}. Мышь захвачена игрой: ${(await g.locked().catch(() => false)) ? 'да' : 'нет'}. Осталось вызовов: ${MAX - calls}.${errs}${fail}` });
  return content;
}

tool('play', 'Выполнить шаги по порядку (до 60 секунд) и получить до 6 снимков экрана.', { steps: STEPS }, ['steps'],
  (a) => playing((g, s) => g.play(a.steps, s)));
tool('new_world', 'Открыть игру заново с чистым профилем.', {}, [], () => playing((g) => g.fresh()));

async function goto(g, c, shot) {
  if (c.js) await g.page.evaluate(c.js);
  await g.page.waitForTimeout(600);
  await g.play(c.then || [], shot);
  await g.page.waitForTimeout(1500);
}

if (ROLE === 'judge') {
  const str = { type: 'string' }, list = { type: 'array', items: str }, num = { type: 'number', minimum: 0, maximum: 100 };
  const obj = (properties, required = Object.keys(properties)) => ({ type: 'object', properties, required, additionalProperties: false });
  const anchors = JSON.parse(fs.readFileSync(new URL('./anchors.json', import.meta.url))).filter((a) => a.slug !== process.env.SLUG);
  tool('anchors', 'Показать эталоны: игры, которые человек уже оценил. Вызов не тратит лимит.', {}, [], async () => anchors.flatMap((a, i) => [
    { type: 'text', text: `Эталон ${i + 1}: ${a.score} из 100. ${a.text}` },
    ...[0, 1].map((k) => path.join(os.homedir(), 'bench-runs/judge/thumbs', a.id, `s${k}.jpg`)).filter((f) => fs.existsSync(f)).map((f) => ({ type: 'image', mimeType: 'image/jpeg', data: fs.readFileSync(f).toString('base64') })),
  ]));
  tool('first_impression', `Записать первое впечатление обычного игрока (не раньше ${MIN_BLIND} действий). В ответ придёт карта игры, и заработает goto.`, { score: num, text: str }, ['score', 'text'], async (a) => {
    if (calls < MIN_BLIND) throw new Error(`рано: поиграй ещё, сделано ${calls} из ${MIN_BLIND} действий`);
    if (!first) first = { ...a, calls };
    const { controls, points, features } = map, names = /\b(claude|anthropic|opus|sonnet|openai|chatgpt|gemini|deepseek|qwen|grok|mistral)\b/gi;
    return [{ type: 'text', text: JSON.stringify({ controls, points: points.map(({ id, what }) => ({ id, what })), features }, null, 1).replace(names, 'AI') }];
  });
  tool('goto', 'Перенестись к точке карты по её id. Игра должна быть уже начата.', { id: str }, ['id'],
    (a) => { if (!first) throw new Error('сначала first_impression'); return playing((g, s) => { const c = map.points.find((p) => p.id === a.id); if (!c) throw new Error('нет такой точки'); return goto(g, c, s); }); });
  const seen = { type: 'array', items: obj({ what: str, shot: { type: 'integer' } }) };
  tool('submit', 'Сдать оценку. Один раз, в самом конце.', {
    playable: { type: 'string', enum: ['yes', 'no'] }, style: { type: 'string', enum: ['копия Minecraft', 'своя игра'] },
    impression: obj({ score: num, why: str, plus: list, minus: list }),
    depth: obj({ score: num, why: str, seen, missing: list }),
    reliability: obj({ score: num, why: str, bugs: { type: 'array', items: obj({ what: str, shot: { type: 'integer' }, weight: { type: 'string', enum: ['мелкий', 'заметный', 'серьёзный'] } }) } }),
    summary: str,
  }, ['playable', 'style', 'impression', 'depth', 'reliability', 'summary'], async (a) => {
    if (!first) throw new Error('сначала first_impression');
    const bad = [...a.depth.seen, ...a.reliability.bugs].filter((e) => !(e.shot >= 1 && e.shot <= n)).map((e) => e.what);
    if (bad.length) throw new Error(`не принято, нужен номер снимка 1–${n}: ${bad.join('; ')}`);
    sent = true; fs.writeFileSync(path.join(DIR, `${process.env.OUT}.json`), JSON.stringify({ ...a, first, calls, shots: n }, null, 1));
    return [{ type: 'text', text: 'Принято, оценка уже не изменится. Последний вопрос: вызови guess и скажи, какая модель, по-твоему, сделала игру и по каким признакам.' }];
  });
  tool('guess', 'Догадка об авторе игры, только после submit.', { model: str, sure: { type: 'number', description: '0–100' }, why: str }, ['model', 'sure', 'why'], async (a) => {
    if (!sent) throw new Error('сначала submit');
    const f = path.join(DIR, `${process.env.OUT}.json`); fs.writeFileSync(f, JSON.stringify({ ...JSON.parse(fs.readFileSync(f)), guess: a }, null, 1)); done = true;
    return [{ type: 'text', text: 'Спасибо, это всё.' }];
  });
} else {
  tool('js', 'Выполнить выражение JavaScript в глобальной области страницы и получить результат.', { code: { type: 'string' } }, ['code'], async (a) => {
    const g = await ready(); const r = await g.page.evaluate(a.code).catch((e) => `Ошибка: ${e.message}`);
    return [{ type: 'text', text: String(typeof r === 'string' ? r : JSON.stringify(r) ?? 'undefined').slice(0, 4000) }];
  });
  tool('set_patch', 'Вставить в копию игры одну строку сразу после after (after встречается ровно один раз), чтобы вынести нужные переменные в window.__t. Игра перезапустится. Поведение игры менять нельзя.',
    { after: { type: 'string' }, insert: { type: 'string' } }, ['after', 'insert'], async (a) => {
      const old = patch; patch = a; let h; try { h = patched(); } catch (e) { patch = old; throw e; }
      return playing(async (g) => { g.html = h; await g.fresh(); });
    });
  const point = { type: 'object', additionalProperties: false, required: ['id', 'what'], properties: {
    id: { type: 'string', description: 'p1, p2, …' }, what: { type: 'string', description: 'нейтрально, что там должно быть и как на это посмотреть' }, js: { type: 'string' }, then: STEPS } };
  tool('submit', 'Сдать карту. Точки проверяются: каждая запускается в новой игре.', {
    start: { ...STEPS, description: 'шаги от загрузки страницы до момента, когда уже можно ходить' },
    controls: { type: 'array', items: { type: 'string' }, description: '«KeyF: полёт»' },
    points: { type: 'array', items: point, maxItems: 24 },
    features: { type: 'array', items: { type: 'string' }, description: 'что ещё есть в игре и как это вызвать, без точек' },
  }, ['start', 'controls', 'points', 'features'], async (a) => {
    const g = await ready(); g.html = patched(); await g.fresh(); await g.play(a.start);
    const bad = [];
    for (const p of a.points) { try { await goto(g, p); } catch (e) { bad.push(`${p.id}: ${e.message.slice(0, 200)}`); } }
    if (bad.length) throw new Error(`не принято, точки падают: ${bad.join('; ')}`);
    fs.writeFileSync(mapFile, JSON.stringify({ ...a, patch, calls }, null, 1)); done = true;
    return [{ type: 'text', text: 'Принято.' }];
  });
}

const FREE = ['submit', 'guess', 'anchors', 'first_impression'];
let queue = Promise.resolve(), open = 0;
const quit = async () => { await game?.close(); process.exit(0); };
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
// Claude запускает сервер сам (stdio). Codex и Grok сидят в песочнице и подключаются к нему через nc:
// файлов игры они не видят. Агент может открыть несколько соединений, состояние у них общее.
if (process.env.TCP) net.createServer((c) => { open++; c.on('error', () => {}); serve(c, c, () => { open--; }); }).listen(0, '127.0.0.1', function () { process.stdout.write(`${this.address().port}\n`); });
else serve(process.stdin, process.stdout, quit);
process.on('SIGTERM', quit);
