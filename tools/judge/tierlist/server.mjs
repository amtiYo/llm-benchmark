#!/usr/bin/env node
// Тирлист эталонов: node tools/judge/tierlist/server.mjs → http://localhost:4750
// Порядок сохраняется в tools/judge/tierlist/ranking.json, его читает судья.
import http from 'node:http';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url)), REPO = path.resolve(HERE, '../../..');
const PORT = Number(process.env.PORT || 4750), FILE = process.env.RANKING || path.join(HERE, 'ranking.json');
const THUMBS = path.join(os.homedir(), 'bench-runs/judge/thumbs');
const games = JSON.parse(fs.readFileSync(path.join(HERE, 'games.json'), 'utf8')), byId = new Map(games.map((g) => [g.id, g]));
const START = ['alibaba/qwen4-35b-a3b', 'anthropic/claude-opus-4-7-medium', 'z-ai/glm-5-3', 'google-deepmind/gemini/gemini-4-neon-extra-high', 'xai/grok-4-7-extra-high',
  'openai/gpt/gpt-6-astra-max', 'openai/gpt/gpt-6-3-astra-max', 'anthropic/claude-fable-5-2-max', 'anthropic/claude-sonnet-5-5-max', 'anthropic/claude-opus-5-5-max'];
const TIERS = ['S', 'A', 'B', 'C', 'D', 'F'];
const fresh = () => ({ tiers: Object.fromEntries(TIERS.map((t) => [t, []])), pool: games.filter((g) => START.includes(g.slug)).map((g) => g.id).sort(), notes: {}, blind: true });
const load = () => (fs.existsSync(FILE) ? JSON.parse(fs.readFileSync(FILE, 'utf8')) : fresh());

function clean(s) {
  const seen = new Set(), ids = (a) => (Array.isArray(a) ? a : []).filter((i) => byId.has(i) && !seen.has(i) && seen.add(i));
  const tiers = Object.fromEntries(TIERS.map((t) => [t, ids(s?.tiers?.[t])])), pool = ids(s?.pool);
  const notes = Object.fromEntries(Object.entries(s?.notes || {}).filter(([k, v]) => byId.has(k) && typeof v === 'string' && v.trim()).map(([k, v]) => [k, v.slice(0, 2000)]));
  return { tiers, pool, notes, blind: !!s?.blind };
}
function save(s) {
  // order: от лучшей к худшей, с именами, чтобы файл читался без сайта
  const order = TIERS.flatMap((t) => s.tiers[t].map((id) => ({ tier: t, name: byId.get(id).name, prompt: byId.get(id).prompt, slug: byId.get(id).slug, note: s.notes[id] || '' })));
  fs.writeFileSync(FILE + '.tmp', JSON.stringify({ ...s, order, saved: new Date().toISOString() }, null, 1)); fs.renameSync(FILE + '.tmp', FILE);
}
const shooting = new Set();
function shoot(id) {
  if (shooting.has(id) || fs.existsSync(path.join(THUMBS, id, '3.jpg'))) return;
  shooting.add(id);
  spawn(process.execPath, [path.join(HERE, '../thumbs.mjs'), THUMBS, `${byId.get(id).slug}=${id}`], { stdio: 'ignore' }).on('close', () => shooting.delete(id));
}

http.createServer(async (q, r) => {
  const host = String(q.headers.host || ''), u = new URL(q.url, 'http://x'), send = (c, t, b) => { r.writeHead(c, { 'content-type': t, 'cache-control': 'no-store' }); r.end(b); };
  // каждая игра на своём адресе: сохранения разных игр не смешиваются и до тирлиста им не дотянуться
  const game = host.match(/^g-([0-9a-f]{8})\.localhost:\d+$/);
  if (game) {
    const g = byId.get(game[1]); if (!g || u.pathname !== '/') return send(404, 'text/plain', '');
    return send(200, 'text/html; charset=utf-8', fs.readFileSync(path.join(REPO, 'Результаты моделей', `${g.slug}.html`)));
  }
  if (host !== `localhost:${PORT}` && host !== `127.0.0.1:${PORT}`) return send(403, 'text/plain', '');
  if (q.method === 'GET' && u.pathname === '/') return send(200, 'text/html; charset=utf-8', fs.readFileSync(path.join(HERE, 'index.html')));
  if (q.method === 'GET' && u.pathname === '/state') return send(200, 'application/json', JSON.stringify({ state: load(), games: games.map(({ id, name, prompt }) => ({ id, name, prompt })) }));
  const th = u.pathname.match(/^\/thumb\/([0-9a-f]{8})\/([0-3])\.jpg$/);
  if (q.method === 'GET' && th) {
    const f = path.join(THUMBS, th[1], `${th[2]}.jpg`);
    if (byId.has(th[1]) && fs.existsSync(f)) return send(200, 'image/jpeg', fs.readFileSync(f));
    if (byId.has(th[1])) shoot(th[1]);
    return send(404, 'text/plain', '');
  }
  if (q.method === 'POST' && u.pathname === '/state') {
    if (q.headers.origin !== `http://${host}`) return send(403, 'text/plain', '');
    let b = ''; for await (const c of q) { b += c; if (b.length > 1e6) return send(413, 'text/plain', ''); }
    try { save(clean(JSON.parse(b))); } catch (e) { return send(400, 'text/plain', e.message); }
    return send(200, 'application/json', '{"ok":true}');
  }
  send(404, 'text/plain', '');
}).listen(PORT, '127.0.0.1', () => console.log(`Тирлист: http://localhost:${PORT}`));
