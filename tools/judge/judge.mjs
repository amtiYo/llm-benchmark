#!/usr/bin/env node
// Автооценка игр Run A, правила v3. Судит один Claude; GPT только по прямой просьбе человека: --judges claude,gpt.
// Если две игры ближе 3 баллов: --only pair с ровно двумя играми, судья сравнивает их в обоих порядках.
// Ходьбу отдельно проверяет walk.mjs: если она сломана, балл режется вдвое.
//   node tools/judge/judge.mjs [--jobs 6] [--judges claude,gpt] [--runs 1] [--only scout,perf,walk,judge|pair|quick]
//                              [--out ~/bench-runs/judge] A-P3:vendor/slug …
// Разведчик читает код и даёт карту → скрипты меряют FPS и проверяют ходьбу → судья играет, не видя кода и автора.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawn, spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { parseArgs } from 'node:util';
import { Game } from './game.mjs';
import { PARTS, PROMPTS, total, margin, walkBroken, WALK_FACTOR } from './rubric.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url)), REPO = path.resolve(HERE, '../..'), HOME = os.homedir();
const PROFILES = process.env.BENCH_PROFILES || path.join(HOME, '.bench-profiles');
const { values: o, positionals } = parseArgs({ allowPositionals: true, options: {
  jobs: { type: 'string', default: '6' }, judges: { type: 'string', default: 'claude' }, runs: { type: 'string', default: '1' },
  only: { type: 'string', default: 'scout,perf,walk,judge' }, out: { type: 'string', default: path.join(HOME, 'bench-runs/judge') }, prompt: { type: 'string' } } });
const only = o.only.split(','), MAX ={ scout: 60, judge: 70, pair: 110, quick: 18 };
const JUDGES = {
  claude: { cli: 'claude', model: 'claude-opus-5-5', effort: 'high' },
  gpt: { cli: 'codex', model: 'gpt-6.3-astra', effort: 'high' },
};
const NAMES = /\b(claude|anthropic|opus|sonnet|haiku|openai|chatgpt|gpt[- ]?\d[\w.]*|gemini|deepseek|qwen|kimi|grok|mistral|minimax|glm[- ]?\d[\w.]*)\b/gi;
const json = (f) => JSON.parse(fs.readFileSync(f, 'utf8')), token = (f) => fs.readFileSync(path.join(PROFILES, f), 'utf8').trim();

// GPT закрыты репо, прогоны, профили и личные папки: даже со своим терминалом кода игры не найти.
const SANDBOX = (rw) => `(version 1)(allow default)(deny file-read* file-write* ${['Dev', 'bench-runs', '.bench-profiles', '.claude', '.codex', '.cursor', '.t3', 'Documents', 'Desktop', 'Downloads', 'Pictures'].map((d) => `(subpath "${path.join(HOME, d)}")`).join(' ')} (subpath "/private/tmp/claude-501"))`
  + `(allow file-read* file-write* ${rw.map((d) => `(subpath "${fs.realpathSync(d)}")`).join(' ')})(allow file-read-metadata (subpath "${HOME}"))`;

async function agent({ role, out, dir, slug, prompt, cli, model, effort, more = {} }) {
  const home = fs.mkdtempSync(path.join(os.tmpdir(), 'judge-')), work = path.join(home, 'work'); fs.mkdirSync(work);
  const env = { ROLE: role, OUT: out, DIR: dir, SLUG: slug, MAX_CALLS: String(MAX[more.QUICK ? 'quick' : role]), HOME, PATH: process.env.PATH, ...more };
  const server = [path.join(HERE, 'server.mjs')], base = { PATH: process.env.PATH, HOME: home, TMPDIR: home, LANG: 'ru_RU.UTF-8' };
  let srv, cmd, args, cwd = work, extra = {}, stdin = prompt;
  if (cli !== 'claude') {
    srv = spawn(process.execPath, server, { env: { ...env, TCP: '1' }, stdio: ['ignore', 'pipe', 'inherit'] });
    const port = await new Promise((ok, no) => { srv.stdout.once('data', (d) => ok(String(d).trim())); srv.once('exit', () => no(new Error('сервер игры не запустился'))); });
    srv.port = port;
  }
  if (cli === 'claude') {
    const mcp = path.join(home, 'mcp.json'); fs.writeFileSync(mcp, JSON.stringify({ mcpServers: { game: { command: process.execPath, args: server, env } } }));
    const rd = role === 'scout' ? ['Read', 'Grep'] : []; if (role === 'scout') cwd = path.join(dir, 'game');
    cmd = 'claude'; args = ['-p', '--model', model, '--effort', effort, '--restricted', '--strict-mcp-config', '--mcp-config', mcp, '--tools', rd.join(','), '--allowedTools', 'mcp__game', ...rd, '--output-format', 'json'];
    extra = { CLAUDE_CONFIG_DIR: home, CLAUDE_CODE_OAUTH_TOKEN: token('claude/oauth-token'), CLAUDE_CODE_DISABLE_AUTO_MEMORY: '1', MCP_TOOL_TIMEOUT: '180000', MCP_TIMEOUT: '60000', MAX_MCP_OUTPUT_TOKENS: '80000' };
  } else {
    const ch = path.join(home, '.codex'); fs.mkdirSync(ch); fs.symlinkSync(path.join(PROFILES, 'codex/.codex/auth.json'), path.join(ch, 'auth.json'));
    const off = ['shell_tool', 'unified_exec', 'view_image', 'browser_use', 'browser_use_external', 'in_app_browser', 'computer_use', 'image_generation', 'memories', 'apps', 'plugins', 'multi_agent', 'multi_agent_v2', 'goals'].flatMap((f) => ['--disable', f]);
    cmd = 'sandbox-exec'; args = ['-p', SANDBOX([home, path.join(PROFILES, 'codex/.codex')]), 'codex', 'exec', '--skip-git-repo-check', '-s', 'read-only', '--json', ...off, '-m', model, '-c', `model_reasoning_effort="${effort}"`,
      '-c', 'mcp_servers.game.command="/usr/bin/nc"', '-c', `mcp_servers.game.args=["127.0.0.1","${srv.port}"]`, '-c', 'mcp_servers.game.tool_timeout_sec=180', '-c', 'mcp_servers.game.default_tools_approval_mode="approve"', '-c', 'web_search="disabled"', '-'];
    extra = { CODEX_HOME: ch };
  }
  const t = Date.now();
  const r = await new Promise((ok) => {
    const p = spawn(cmd, args, { cwd, env: { ...base, ...extra } }), log = fs.createWriteStream(path.join(dir, `${out}-agent.log`)); let text = '';
    p.stdout.on('data', (d) => { text += d; log.write(d); }); p.stderr.on('data', (d) => log.write(d));
    const kill = setTimeout(() => p.kill(), (role === 'pair' ? 75 : more.QUICK ? 15 : 45) * 60000);
    p.on('error', (e) => log.write(String(e))); p.on('close', (code) => { clearTimeout(kill); log.end(); ok({ code, text }); });
    p.stdin.end(stdin);
  });
  srv?.kill();
  // Зависшая игра не даёт закрыть свой браузер, и он остаётся грузить видеокарту. Папка home своя у каждого прогона, чужие браузеры не заденет.
  spawnSync('pkill', ['-9', '-f', `${home}/playwright_`]);
  let cost; try { cost = JSON.parse(r.text).total_cost_usd; } catch {}
  return { code: r.code, sec: Math.round((Date.now() - t) / 1000), cost, text: r.text.slice(-1500) };
}

const stat = (f) => {
  const s = [...f].sort((a, b) => b - a), sum = (a) => a.reduce((x, y) => x + y, 0), w = s.slice(0, Math.max(1, Math.ceil(s.length / 100)));
  return { frames: f.length, avg: +(1000 * f.length / sum(f)).toFixed(1), low1: +(1000 * w.length / sum(w)).toFixed(1), worst: Math.round(s[0] || 0), longPerMin: +(f.filter((x) => x > 50).length * 60000 / sum(f)).toFixed(1) };
};
async function perf(dir) {
  const g = new Game(fs.readFileSync(path.join(dir, 'game/game.html'), 'utf8')), map = json(path.join(dir, 'map.json'));
  try {
    await g.open(); await g.play(map.start); await g.page.waitForTimeout(6000);
    const still = await g.frames(() => g.play([{ look: [900, 0] }, { wait: 2500 }, { look: [-900, 150] }, { wait: 2500 }, { hold: ['KeyW'], ms: 2000 }, { hold: ['KeyS'], ms: 2000 }, { look: [1500, -150] }, { wait: 3000 }]));
    // бег по прямой с прыжками и сменой направления: мир всё время догружается
    const walk = await g.frames(async () => { for (let i = 0; i < 4; i++) await g.play([{ hold: ['KeyW', 'ShiftLeft', 'Space'], ms: 8000 }, { look: [i % 2 ? -500 : 500, 0] }]); });
    await g.shot(path.join(dir, 'perf.jpg'));
    return { ok: still.length > 5 && walk.length > 5, still: stat(still), walk: stat(walk), errors: [...new Set(g.errors)].slice(0, 10) };
  } catch (e) { return { ok: false, error: e.message }; } finally { await g.close(); }
}
const perfText = (p) => (p?.ok ? `на месте ${p.still.avg} FPS, на бегу ${p.walk.avg} FPS (худший 1% кадров: ${p.walk.low1} FPS), заметных рывков ${p.walk.longPerMin} в минуту, ошибок в консоли: ${p.errors.length}` : 'не удался');

const fill = (s, v) => s.replace(/\{\{(\w+)\}\}/g, (_, k) => v[k]);
async function pool(jobs, n) { const q = [...jobs]; await Promise.all(Array.from({ length: n }, async () => { while (q.length) await q.shift()().catch((e) => console.log('ошибка:', e.message)); })); }

const items = positionals.map((it) => {
  const [pid, slug] = it.split(/:(.+)/); if (!PROMPTS[pid] || !slug) throw new Error(`нужно A-P3:vendor/slug, а не ${it}`);
  const dir = path.join(o.out, `${pid}--${slug.replaceAll('/', '--')}`); fs.mkdirSync(path.join(dir, 'game'), { recursive: true });
  fs.writeFileSync(path.join(dir, 'game/game.html'), fs.readFileSync(path.join(REPO, 'Результаты моделей', `${slug}.html`), 'utf8').replace(/(<title>)([^<]*)/i, (_, a, t) => a + t.replace(NAMES, 'AI')));
  return { pid, slug, dir };
});
const has = (d, f) => fs.existsSync(path.join(d, f));

async function scout({ slug, dir }) {
  fs.rmSync(path.join(dir, 'map.json'), { force: true }); fs.rmSync(path.join(dir, 'scout-log.jsonl'), { force: true });
  const r = await agent({ role: 'scout', out: 'scout', dir, slug, prompt: fs.readFileSync(path.join(HERE, 'scout.md'), 'utf8'), cli: 'claude', model: 'claude-opus-5-5', effort: 'medium' });
  console.log(slug, 'разведка', r.sec, 'с', has(dir, 'map.json') ? (has(dir, 'walk.json') ? (json(path.join(dir, 'walk.json')).checked ? 'ходьба настроена' : 'НАСТРОЙКА ХОДЬБЫ НЕ ПРОШЛА ПРОВЕРКУ') : 'НЕТ walk.json') : `НЕТ КАРТЫ: ${r.text.slice(-300)}`);
}
// FPS меряем по одной игре. Соседние игры почти не мешают, но случайный рывок бывает: плохой замер повторяем и берём лучший.
let measuring = Promise.resolve();
const measure = ({ slug, dir }) => (measuring = measuring.then(async () => {
  const clean = (p) => p.ok && p.still.avg > 58 && p.walk.avg > 58 && p.still.longPerMin + p.walk.longPerMin < 2, rank = (p) => (p.ok ? p.still.avg + p.walk.avg - p.still.longPerMin - p.walk.longPerMin : -1e9);
  let p = await perf(dir); if (!clean(p)) { const q = await perf(dir); if (rank(q) > rank(p)) p = q; }
  fs.writeFileSync(path.join(dir, 'perf.json'), JSON.stringify(p, null, 1)); console.log(slug, 'замер:', perfText(p));
}).catch((e) => console.log(slug, 'замер не удался:', e.message)));
const walkTest = ({ pid, slug, dir }) => new Promise((ok) => {
  fs.rmSync(path.join(dir, 'walk-result.json'), { force: true });
  if (!has(dir, 'walk.json')) { console.log(slug, 'ходьба не проверена: нет walk.json'); return ok(); }
  spawn(process.execPath, [path.join(HERE, 'walk.mjs'), '--out', o.out, `${pid}:${slug}`], { stdio: ['ignore', 'inherit', 'inherit'] }).on('close', ok);
});
async function judge({ pid, slug, dir }, name, run) {
    if (!has(dir, 'map.json')) return console.log(slug, 'нет карты');
    const out = `v2-${name}-${run}`; for (const f of [`${out}.json`, `${out}-log.jsonl`]) fs.rmSync(path.join(dir, f), { force: true });
    const prompt = o.prompt || fill(fs.readFileSync(path.join(HERE, 'judge.md'), 'utf8'), { PROMPT_ID: pid, PROMPT: fs.readFileSync(path.join(HERE, '../prompts', `${pid}.txt`), 'utf8').trim(), NOTE: PROMPTS[pid], MAX: MAX.judge,
      PERF: perfText(has(dir, 'perf.json') && json(path.join(dir, 'perf.json'))) });
    const r = await agent({ role: 'judge', out, dir, slug, prompt, ...JUDGES[name] });
    if (!has(dir, `${out}.json`)) return console.log(slug, name, r.sec, 'с НЕ СДАЛ:', r.text.slice(-600));
    const s = json(path.join(dir, `${out}.json`)), walk = has(dir, 'walk-result.json') ? json(path.join(dir, 'walk-result.json')) : null;
    console.log(slug, name, `${r.sec} с`, r.cost ? `$${r.cost.toFixed(2)}` : '', `→ ${total(s, walk)}${!walk ? ' (ходьба не проверена)' : walkBroken(walk) ? ' (ходьба сломана)' : ''}:`, Object.keys(PARTS).map((k) => `${k} ${s[k].score}`).join(', '), `; точек ${s.visited.one}${s.covered ? '' : ', НЕ ЗАСЧИТЫВАТЬ: карта не обойдена'}`);
}

const QUICK_TRUST = 25;   // выше этого быстрый судья завышает на 7–14 баллов, проверено на шести играх
// Быстрый судья: только игра вслепую, без разведки, карты, замера и скрипта ходьбы. Для игр, которые явно внизу таблицы.
async function quick({ pid, slug, dir }) {
  const out = 'quick-claude', file = path.join(dir, `${out}.json`), t0 = Date.now();
  const prompt = fill(fs.readFileSync(path.join(HERE, 'quick.md'), 'utf8'), { PROMPT_ID: pid, PROMPT: fs.readFileSync(path.join(HERE, '../prompts', `${pid}.txt`), 'utf8').trim(), NOTE: PROMPTS[pid], MAX: MAX.quick });
  const r = await agent({ role: 'judge', out, dir, slug, prompt, ...JUDGES.claude, more: { QUICK: '1' } });
  if (!fs.existsSync(file) || fs.statSync(file).mtimeMs < t0) return console.log(slug, 'быстро', r.sec, 'с НЕ СДАЛ:', r.text.slice(-600));
  const s = json(file), raw = Object.entries(PARTS).reduce((a, [k, w]) => a + s[k].score * w / 100, 0);
  console.log(slug, 'быстро', `${r.sec} с`, r.cost ? `$${r.cost.toFixed(2)}` : '', `→ ${(raw * (s.walking.state === 'Broken' ? WALK_FACTOR : 1)).toFixed(1)}:`, Object.keys(PARTS).map((k) => `${k} ${s[k].score}`).join(', '), `; ходьба ${s.walking.state}, действий ${s.calls}${raw >= QUICK_TRUST ? `, выше ${QUICK_TRUST}: в таблицу не писать, нужен полный судья` : ''}`);
}

// Конвейер: каждая игра идёт по своим этапам, не дожидаясь остальных. Одновременно --jobs игр.
await pool(items.map((it) => async () => {
  if (only.includes('quick')) return quick(it);
  if (only.includes('scout')) await scout(it);
  if (!has(it.dir, 'map.json')) return only.includes('pair') || console.log(it.slug, 'нет карты, дальше не иду');
  await Promise.all([only.includes('perf') && measure(it), only.includes('walk') && walkTest(it)]);
  if (only.includes('judge')) for (let run = 1; run <= +o.runs; run++) for (const name of o.judges.split(',')) await judge(it, name, run);
}), +o.jobs);
if (only.includes('pair')) {
  if (items.length !== 2 || items[0].pid !== items[1].pid) throw new Error('для pair нужны ровно две игры с одним промптом');
  const pid = items[0].pid, dir = path.join(o.out, `pair--${items.map((i) => i.slug.split('/').pop()).sort().join('--')}`), jobs = []; fs.mkdirSync(dir, { recursive: true });
  for (let run = 1; run <= +o.runs; run++) for (const order of [0, 1]) for (const name of o.judges.split(',')) jobs.push(async () => {
    const [a, b] = order ? [items[1], items[0]] : items, out = `${name}-${run}-${order ? 'ba' : 'ab'}`;
    for (const f of [`${out}.json`, `${out}-log.jsonl`]) fs.rmSync(path.join(dir, f), { force: true });
    const p = (i) => perfText(has(i.dir, 'perf.json') && json(path.join(i.dir, 'perf.json')));
    const prompt = fill(fs.readFileSync(path.join(HERE, 'pair.md'), 'utf8'), { PROMPT_ID: pid, PROMPT: fs.readFileSync(path.join(HERE, '../prompts', `${pid}.txt`), 'utf8').trim(), NOTE: PROMPTS[pid], MAX: MAX.pair, PERF_A: p(a), PERF_B: p(b) });
    const r = await agent({ role: 'pair', out, dir, slug: '', prompt, ...JUDGES[name], more: { DIR_A: a.dir, DIR_B: b.dir, SLUG_A: a.slug, SLUG_B: b.slug } });
    if (!has(dir, `${out}.json`)) return console.log(out, r.sec, 'с НЕ СДАЛ:', r.text.slice(-600));
    const s = json(path.join(dir, `${out}.json`)), m = margin(s); console.log(out, `${r.sec} с`, r.cost ? `$${r.cost.toFixed(2)}` : '', `→ ${m >= 0 ? a.slug : b.slug} лучше на ${Math.abs(m)};`, Object.keys(PARTS).map((k) => `${k} ${s[k].better} +${s[k].by}`).join(', '), `; целиком ${s[s.keep]}; точек ${s.visited.A} и ${s.visited.B}${s.covered ? '' : ', НЕ ЗАСЧИТЫВАТЬ: карта не обойдена'}`);
  });
  await pool(jobs, +o.jobs);
}
process.exit(0);
