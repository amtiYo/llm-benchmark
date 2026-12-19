// Правила оценки v3 (2026-12-19): три части по 0–100 относительно эталонов человека. Веса согласованы с человеком.
export const PARTS = { impression: 70, depth: 20, reliability: 10 };
export const UNPLAYABLE_CAP = 10, WALK_CAP = 30, CLOSE = 3;  // ближе 3 баллов решает прямое сравнение, затем код

export const PROMPTS = {
  'A-P1': 'Это подробное задание на основные механики. Украшений и дополнительных систем в нём не просили.',
  'A-P2': 'Кроме списка механик просили, чтобы игра выглядела и ощущалась как настоящий Minecraft. Сходство с ним здесь достоинство.',
  'A-P3': 'Просили воксельную песочницу в духе Minecraft, а остальное оставили на усмотрение автора. Близкая копия Minecraft и своя оригинальная игра на кубиках одинаково правильные ответы: ни за то, ни за другое баллы не добавляй и не снимай.',
};

// Ходьба сломана, если walk.mjs поймал игрока внутри блока, на стене, за стеной, под полом или на высоте без прыжка.
export const walkBroken = (w) => !!w && (w.inBlock > 0 || w.inBlockWorldFrames > 60 || w.popped > 0 || w.climbed > 0 || w.escaped || w.fell);

export function total(r, walk) {
  const t = Object.entries(PARTS).reduce((a, [k, w]) => a + r[k].score * w / 100, 0);
  return +Math.min(t, r.playable === 'no' ? UNPLAYABLE_CAP : 100, walkBroken(walk) ? WALK_CAP : 100).toFixed(1);
}

// Прямое сравнение: на сколько баллов A лучше B (минус: лучше B).
export const margin = (r) => +Object.entries(PARTS).reduce((a, [k, w]) => a + { A: 1, B: -1, равны: 0 }[r[k].better] * r[k].by * w / 100, 0).toFixed(1);
