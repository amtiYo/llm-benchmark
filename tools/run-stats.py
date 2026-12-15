#!/usr/bin/env python3
"""Токены и цена прогона B-* по сессиям агента, с субагентами.

    tools/run-stats.py <папка прогона в ~/bench-runs> [--model id] [--provider openai|anthropic] [--until 2026-12-15T12:45:00]

Читает сессии Codex ($run/home/.codex/sessions) или Claude Code ($run/home/.claude/projects).
Цены берёт из models.dev по API-прайсу модели, с учётом тарифа длинного контекста.
Печатает markdown-таблицы для описания релиза.
"""
import argparse, collections, glob, json, os, re, sys, urllib.request

def load_prices(provider, model):
    req = urllib.request.Request('https://models.dev/api.json', headers={'User-Agent': 'curl/8'})
    with urllib.request.urlopen(req, timeout=60) as r:
        cat = json.load(r)
    m = cat.get(provider, {}).get('models', {}).get(model)
    if not m:
        sys.exit(f'нет {provider}/{model} в models.dev')
    c = m['cost']
    tiers = [(t['tier']['size'], t) for t in c.get('tiers', []) if t.get('tier', {}).get('type') == 'context']
    return c, sorted(tiers, key=lambda x: x[0])

def price_for(ctx, base, tiers):
    p = base
    for size, t in tiers:
        if ctx > size:
            p = t
    return p

def codex_requests(run, until=None):
    """(агент, input, cached, cache_write, output, reasoning) на каждый запрос к модели."""
    for f in sorted(glob.glob(f'{run}/home/.codex/sessions/**/*.jsonl', recursive=True)):
        name = 'main'
        seen = set()
        with open(f) as fh:
            for line in fh:
                r = json.loads(line)
                if until and r.get('timestamp', '') > until:
                    break
                p = r.get('payload', {})
                if r.get('type') == 'session_meta':
                    sub = (p.get('source') or {}).get('subagent') if isinstance(p.get('source'), dict) else None
                    if sub:
                        name = (sub.get('thread_spawn') or {}).get('agent_path', 'subagent').lstrip('/').replace('root/', '')
                if p.get('type') == 'token_count' and p.get('info') and p['info'].get('last_token_usage'):
                    key = json.dumps(p['info'].get('total_token_usage'))
                    if key in seen:
                        continue
                    seen.add(key)
                    u = p['info']['last_token_usage']
                    yield name, u['input_tokens'], u.get('cached_input_tokens', 0), u.get('cache_write_input_tokens', 0), u['output_tokens'], u.get('reasoning_output_tokens', 0)

def claude_requests(run, until=None):
    for f in sorted(glob.glob(f'{run}/home/.claude/projects/**/*.jsonl', recursive=True)):
        name = 'main' if '/subagents/' not in f else os.path.basename(f)[:-6]
        seen = set()
        with open(f) as fh:
            for line in fh:
                r = json.loads(line)
                if until and r.get('timestamp', '') > until:
                    break
                msg = r.get('message') or {}
                u = msg.get('usage')
                if r.get('type') != 'assistant' or not u or msg.get('id') in seen:
                    continue
                seen.add(msg.get('id'))
                cached = u.get('cache_read_input_tokens', 0)
                write = u.get('cache_creation_input_tokens', 0)
                inp = u.get('input_tokens', 0) + cached + write
                yield name, inp, cached, write, u.get('output_tokens', 0), 0

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('run')
    ap.add_argument('--model')
    ap.add_argument('--provider')
    ap.add_argument('--until', help='UTC ISO-время конца прогона: вопросы модели после прогона не считать')
    a = ap.parse_args()
    run = os.path.abspath(os.path.expanduser(a.run))
    codex = bool(glob.glob(f'{run}/home/.codex/sessions/**/*.jsonl', recursive=True))
    provider = a.provider or ('openai' if codex else 'anthropic')
    model = a.model
    if not model:
        log = open(f'{run}/agent.log', errors='replace').read(4000)
        mm = re.search(r'^model: (\S+)', log, re.M)
        model = mm.group(1) if mm else sys.exit('укажи --model')
    base, tiers = load_prices(provider, model)
    reqs = codex_requests(run, a.until) if codex else claude_requests(run, a.until)

    T = collections.defaultdict(lambda: collections.Counter())
    for name, inp, cached, write, out, reason in reqs:
        p = price_for(inp, base, tiers)
        fresh = inp - cached - write
        t = T[name]
        t['req'] += 1; t['in'] += inp; t['cached'] += cached; t['write'] += write
        t['fresh'] += fresh; t['out'] += out; t['reason'] += reason
        t['max_ctx'] = max(t['max_ctx'], inp)
        t['$cached'] += cached * p.get('cache_read', 0) / 1e6
        t['$write'] += write * p.get('cache_write', p['input']) / 1e6
        t['$fresh'] += fresh * p['input'] / 1e6
        t['$out'] += out * p['output'] / 1e6
    tot = collections.Counter()
    for t in T.values():
        for k, v in t.items():
            tot[k] = max(tot[k], v) if k == 'max_ctx' else tot[k] + v
    cost = lambda t: t['$cached'] + t['$write'] + t['$fresh'] + t['$out']
    M = lambda n: f'{n / 1e6:.2f} M'

    print(f'Цены: {provider}/{model} из models.dev, $ за 1M: вход {base["input"]}, кэш {base.get("cache_read")}, выход {base["output"]}'
          + (f'; после {tiers[0][0] // 1000}k контекста {tiers[0][1]["input"]}/{tiers[0][1]["cache_read"]}/{tiers[0][1]["output"]}' if tiers else ''))
    print()
    print('| | Токены | Стоимость |')
    print('|---|---:|---:|')
    print(f'| Вход из кэша | {M(tot["cached"])} | ${tot["$cached"]:.2f} |')
    if tot['write']:
        print(f'| Запись в кэш | {M(tot["write"])} | ${tot["$write"]:.2f} |')
    print(f'| Вход без кэша | {M(tot["fresh"])} | ${tot["$fresh"]:.2f} |')
    rs = f' (из них рассуждения {tot["reason"] / 1e3:.0f} тыс.)' if tot['reason'] else ''
    print(f'| Выход{rs} | {M(tot["out"])} | ${tot["$out"]:.2f} |')
    print(f'| **Всего** | **{M(tot["in"] + tot["out"])}** | **${cost(tot):.2f}** |')
    print()
    print('| Агент | Запросов | Токены | Стоимость |')
    print('|---|---:|---:|---:|')
    for name, t in sorted(T.items(), key=lambda kv: -cost(kv[1])):
        print(f'| {name} | {t["req"]} | {M(t["in"] + t["out"])} | ${cost(t):.2f} |')
    print()
    print(f'Запросов {tot["req"]}, максимальный контекст {tot["max_ctx"] / 1e3:.0f} тыс., '
          f'доля кэша во входе {100 * tot["cached"] / max(tot["in"], 1):.1f}%')

if __name__ == '__main__':
    main()
