#!/usr/bin/env node
// Автооценка игр Run A.
//   node tools/judge/judge.mjs [--jobs 2] [--model claude-opus-5-5] [--effort high] [--scout-effort medium]
//                              [--only scout,judge,perf] [--out ~/bench-runs/judge] A-P3:vendor/slug …
// Разведчик читает код и даёт карту → судья играет без кода → скрипт меряет FPS (по одной игре).
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { parseArgs } from 'node:util';
import { Game } from './game.mjs';
import { CHECKS, SIZES, PROMPTS, score } from './rubric.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url)), REPO = path.resolve(HERE, '../..');
const { values: o, positionals } = parseArgs({ allowPositionals: true, options: {
  jobs: { type: 'string', default: '2' }, model: { type: 'string', default: 'claude-opus-5-5' }, effort: { type: 'string', default: 'high' },
  'scout-effort': { type: 'string', default: 'medium' }, only: { type: 'string', default: 'scout,judge,perf' },
  out: { type: 'string', default: path.join(os.homedir(), 'bench-runs/judge') } } });
const token = fs.readFileSync(path.join(process.env.BENCH_PROFILES || path.join(os.homedir(), '.bench-profiles'), 'claude/oauth-token'), 'utf8').trim();
const only = o.only.split(','), MAX = { scout: 50, judge: 60 };

// Имена моделей и компаний в видимом тексте выдали бы автора.
const NAMES = /\b(claude|anthropic|opus|sonnet|haiku|openai|chatgpt|gpt[- ]?\d[\w.]*|gemini|deepseek|qwen|kimi|grok|mistral|minimax|glm[- ]?\d[\w.]*)\b/gi;

function agent(role, dir, prompt, effort) {
  const home = path.join(dir, `${role}-home`); fs.mkdirSync(home, { recursive: true });
  const mcp = path.join(dir, `${role}-mcp.json`);
  fs.writeFileSync(mcp, JSON.stringify({ mcpServers: { game: { command: process.execPath, args: [path.join(HERE, 'server.mjs')], env: { ROLE: role, DIR: dir, MAX_CALLS: String(MAX[role]), HOME: os.homedir() } } } }));
  const args = ['-p', '--model', o.model, '--effort', effort, '--restricted', '--strict-mcp-config', '--mcp-config', mcp,
    '--tools', role === 'scout' ? 'Read,Grep' : '', '--allowedTools', 'mcp__game', ...(role === 'scout' ? ['Read', 'Grep'] : []), '--output-format', 'json'];
  // судья стартует в пустой папке, разведчик в папке с одним файлом игры
  const cwd = path.join(dir, role === 'scout' ? 'game' : 'empty'); fs.mkdirSync(cwd, { recursive: true });
  const t = Date.now();
  return new Promise((ok) => {
    const p = spawn('claude', args, { cwd, env: { PATH: process.env.PATH, HOME: home, TMPDIR: os.tmpdir(), LANG: 'ru_RU.UTF-8', CLAUDE_CONFIG_DIR: home,
      CLAUDE_CODE_OAUTH_TOKEN: token, CLAUDE_CODE_DISABLE_AUTO_MEMORY: '1', MCP_TOOL_TIMEOUT: '180000', MCP_TIMEOUT: '60000', MAX_MCP_OUTPUT_TOKENS: '60000' } });
    let out = '', err = ''; p.stdout.on('data', (d) => (out += d)); p.stderr.on('data', (d) => (err += d));
    const kill = setTimeout(() => p.kill(), 40 * 60000);
    p.on('close', (code) => { clearTimeout(kill); fs.writeFileSync(path.join(dir, `${role}-out.json`), out + err);
      let r = {}; try { r = JSON.parse(out); } catch {} ok({ code, sec: Math.round((Date.now() - t) / 1000), usage: r.usage, cost: r.total_cost_usd, turns: r.num_turns }); });
    p.stdin.end(prompt);
  });
}

const stat = (f) => {
  const s = [...f].sort((a, b) => b - a), sum = (a) => a.reduce((x, y) => x + y, 0), w = s.slice(0, Math.max(1, Math.ceil(s.length / 100)));
  return { frames: f.length, avg: +(1000 * f.length / sum(f)).toFixed(1), low1: +(1000 * w.length / sum(w)).toFixed(1), worst: Math.round(s[0] || 0), longPerMin: +(f.filter((x) => x > 50).length * 60000 / sum(f)).toFixed(1) };
};
async function perf(dir) {
  const g = new Game(fs.readFileSync(path.join(dir, 'game/game.html'), 'utf8')), map = JSON.parse(fs.readFileSync(path.join(dir, 'map.json')));
  try {
    await g.open(); await g.play(map.start); await g.page.waitForTimeout(6000);
    const still = await g.frames(() => g.play([{ look: [900, 0] }, { wait: 2500 }, { look: [-900, 150] }, { wait: 2500 }, { hold: ['KeyW'], ms: 2000 }, { hold: ['KeyS'], ms: 2000 }, { look: [1500, -150] }, { wait: 3000 }]));
    // бег по прямой с прыжками и сменой направления: мир всё время догружается
    const walk = await g.frames(async () => { for (let i = 0; i < 4; i++) await g.play([{ hold: ['KeyW', 'ShiftLeft', 'Space'], ms: 8000 }, { look: [i % 2 ? -500 : 500, 0] }]); });
    await g.shot(path.join(dir, 'perf.jpg'));
    return { ok: still.length > 5 && walk.length > 5, still: stat(still), walk: stat(walk), errors: [...new Set(g.errors)].slice(0, 10) };
  } catch (e) { return { ok: false, error: e.message }; } finally { await g.close(); }
}

const fill = (s, v) => s.replace(/\{\{(\w+)\}\}/g, (_, k) => v[k]);
const read = (f) => fs.readFileSync(path.join(HERE, f), 'utf8');
async function play(item) {
  const [pid, slug] = item.split(/:(.+)/); if (!PROMPTS[pid] || !slug) throw new Error(`нужно A-P3:vendor/slug, а не ${item}`);
  const dir = path.join(o.out, `${pid}--${slug.replaceAll('/', '--')}`), src = path.join(REPO, 'Результаты моделей', `${slug}.html`);
  fs.mkdirSync(path.join(dir, 'game'), { recursive: true });
  fs.writeFileSync(path.join(dir, 'game/game.html'), fs.readFileSync(src, 'utf8').replace(/(<title>)([^<]*)/i, (_, a, t) => a + t.replace(NAMES, 'AI')));
  const meta = path.join(dir, 'meta.json'), m = fs.existsSync(meta) ? JSON.parse(fs.readFileSync(meta)) : {};
  Object.assign(m, { slug, prompt: pid, model: o.model, effort: o.effort }); const save = () => fs.writeFileSync(meta, JSON.stringify(m, null, 1));
  if (only.includes('scout')) { fs.rmSync(path.join(dir, 'map.json'), { force: true }); m.scout = await agent('scout', dir, read('scout.md'), o['scout-effort']); save(); console.log(slug, 'разведка', m.scout.sec, 'с, $', m.scout.cost); }
  if (!fs.existsSync(path.join(dir, 'map.json'))) { console.log(slug, 'НЕТ КАРТЫ'); return dir; }
  if (only.includes('judge')) {
    fs.rmSync(path.join(dir, 'report.json'), { force: true });
    const { start, controls, points, features } = JSON.parse(fs.readFileSync(path.join(dir, 'map.json')));
    const prompt = fill(read('judge.md'), { PROMPT_ID: pid, PROMPT: fs.readFileSync(path.join(HERE, '../prompts', `${pid}.txt`), 'utf8').trim(), NOTE: PROMPTS[pid].note, MAX: MAX.judge,
      MAP: JSON.stringify({ start, controls, points: points.map(({ id, what }) => ({ id, what })), features }, null, 1).replace(NAMES, 'AI'),
      CHECKS: CHECKS.map(([id, , , q]) => `- \`${id}\`: ${q}`).join('\n'), SIZES: Object.entries(SIZES).map(([k, [, d]]) => `- \`${k}\`, ${d}`).join('\n') });
    fs.writeFileSync(path.join(dir, 'judge-prompt.txt'), prompt);
    m.judge = await agent('judge', dir, prompt, o.effort); save(); console.log(slug, 'судья', m.judge.sec, 'с, $', m.judge.cost, fs.existsSync(path.join(dir, 'report.json')) ? '' : 'НЕ СДАЛ');
  }
  return dir;
}

const dirs = [], todo = [...positionals];
await Promise.all(Array.from({ length: +o.jobs }, async () => { while (todo.length) { const it = todo.shift(); try { dirs.push(await play(it)); } catch (e) { console.log(it, 'ошибка:', e.message); } } }));
for (const dir of dirs) {
  const f = (n) => path.join(dir, n), has = (n) => fs.existsSync(f(n)), js = (n) => JSON.parse(fs.readFileSync(f(n)));
  if (only.includes('perf') && has('map.json')) fs.writeFileSync(f('perf.json'), JSON.stringify(await perf(dir), null, 1));
  if (!has('report.json')) continue;
  const m = js('meta.json'); m.score = score(m.prompt, js('report.json'), has('perf.json') ? js('perf.json') : null);
  fs.writeFileSync(f('meta.json'), JSON.stringify(m, null, 1));
  const s = m.score; console.log(`${m.slug} [${m.prompt}] ${s.percent ?? '—'}%${s.broken.length ? ` СЛОМАНА (${s.broken})` : ''}: механики ${s.mechanics}/12, визуал ${s.visual}/11, оптимизация ${s.optimization}/7, находки ${s.bonusRaw}${s.bonusCounts ? '' : ' (не в счёт)'}${s.untested.length ? `, не проверено: ${s.untested}` : ''}`);
}
process.exit(0);
