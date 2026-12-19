// Критерии из «Шаблоны/Оценка опыта использования.md», разложенные на проверки «да / частично / нет».
// Баллы считает код, судья отвечает только на вопросы.
export const CHECKS = [
  ['world_solid', 'mechanics', 1, 'Мир собран из кубических блоков и целый: нет дыр, пропавших граней, висящих столбов вместо земли.'],
  ['world_chunks', 'mechanics', 1, 'При ходьбе на 100+ блоков появляются новые участки мира, в край или пустоту не упираешься.'],
  ['terrain_hills', 'mechanics', 1, 'В рельефе есть и холмы, и равнины.'],
  ['terrain_natural', 'mechanics', 1, 'Рельеф выглядит правдоподобно и меняется от места к месту, это не одинаковые бугры и не шум.'],
  ['blocks_display', 'mechanics', 1, 'Блоки разных видов легко отличить, грани нарисованы правильно.'],
  ['block_break', 'mechanics', 1, 'ЛКМ ломает именно тот блок, на который смотришь.'],
  ['block_place', 'mechanics', 1, 'ПКМ ставит блок выбранного вида к той грани, на которую смотришь.'],
  ['drop_item', 'mechanics', 0.5, 'Из сломанного блока выпадает маленький предмет.'],
  ['drop_physics', 'mechanics', 0.5, 'Выпавший предмет крутится и падает на землю.'],
  ['pickup', 'mechanics', 1, 'Предмет сам подбирается, когда подходишь, и попадает в инвентарь.'],
  ['inv_counts', 'mechanics', 0.5, 'Инвентарь показывает количество по каждому виду блоков, числа меняются верно.'],
  ['inv_select', 'mechanics', 0.5, 'Можно выбрать слот, и выбор виден.'],
  ['walk_jump', 'mechanics', 0.5, 'WASD и прыжок работают.'],
  ['collision', 'mechanics', 0.5, 'Сквозь блоки не проходишь, в землю не проваливаешься, не застреваешь.'],
  ['look', 'mechanics', 1, 'Камера от первого лица крутится мышью ровно и без рывков, курсор скрыт.'],
  ['crosshair', 'visual', 1, 'Есть прицел.'],
  ['outline', 'visual', 1, 'Блок под прицелом обведён или подсвечен.'],
  ['depth_light', 'visual', 1, 'Есть объём: освещение, тени или затемнение в углах.'],
  ['depth_air', 'visual', 1, 'Даль и небо сделаны: туман или дымка, небо, облака или солнце.'],
  ['ui_clean', 'visual', 1, 'Интерфейс читаемый и аккуратный, ничего не наезжает и не обрезано.'],
  ['ui_finished', 'visual', 1, 'Интерфейс выглядит как у готовой игры, а не как отладочная страница.'],
  ['tex_present', 'visual', 1, 'У блоков есть текстуры, а не сплошная заливка.'],
  ['tex_quality', 'visual', 1, 'Текстуры хорошо нарисованы и в одном стиле.'],
  ['variety_4', 'visual', 1, 'В мире встречается не меньше 4 видов блоков.'],
  ['variety_8', 'visual', 1, 'В мире встречается не меньше 8 видов блоков.'],
  ['feedback', 'visual', 1, 'Действия чувствуются: трещины, частицы, движение руки, звук.'],
];

export const SIZES = {
  small: [0.25, 'мелочь: покачивание камеры, частицы листвы, счётчик FPS, настройка чувствительности'],
  medium: [0.5, 'заметная функция: бег и приседание, полёт, сохранение мира, смена дня и ночи, звуки, вода, мини-карта'],
  large: [1, 'целая система: крафт, мобы с поведением, здоровье с голодом и уроном, пещеры с рудами, разные биомы, тени от солнца'],
};
const VAL = { yes: 1, partly: 0.5, no: 0, untested: 0 };

// В A-P1 бонусы не просили, поэтому в балл они не идут, только в отчёт.
export const PROMPTS = {
  'A-P1': { bonus: false, note: 'Это подробное задание на основные механики. Про украшения и дополнительные системы в нём не сказано: их отсутствие не ошибка.' },
  'A-P2': { bonus: true, note: 'Кроме списка механик просили, чтобы игра выглядела и ощущалась как настоящий Minecraft, а неописанное модель сделала по своему усмотрению. Находки сверх списка здесь важны.' },
  'A-P3': { bonus: true, note: 'Задание короткое: почти всё оставлено на усмотрение модели, и её прямо просили добавить механики, системы, эффекты и полировку. Находки сверх основы здесь важны не меньше основы.' },
};

export function perfScore(p) {
  if (!p || !p.ok) return null;
  const step = (v, t) => t.find(([lim]) => v >= lim)?.[1] ?? 0;
  const normal = step(p.still.low1, [[55, 4], [45, 3.5], [35, 3], [28, 2.5], [20, 2], [12, 1], [6, 0.5]]);
  const j = p.walk.longPerMin;
  const loading = j <= 2 ? 2 : j <= 8 ? 1.5 : j <= 25 ? 1 : j <= 60 ? 0.5 : 0;
  const errors = p.errors.length === 0 ? 1 : p.errors.length <= 2 ? 0.5 : 0;
  return { normal, loading, errors, total: normal + loading + errors };
}

// Потолок итога, если сломано главное: меню и текстуры не спасают игру, в которую нельзя играть.
// 10: нет цельного мира, ходьбы или камеры. 30: мир есть, но блоки не ломаются или не ставятся.
export const CAPS = { world_solid: 10, walk_jump: 10, look: 10, block_break: 30, block_place: 30 };
export const BONUS_MAX = 10;

export function score(promptId, rep, perf) {
  const sum = (sec) => CHECKS.filter((c) => c[1] === sec).reduce((a, [id, , pts]) => a + pts * VAL[rep.checks[id].answer], 0);
  const mechanics = sum('mechanics'), visual = sum('visual'), opt = perfScore(perf);
  const bonusRaw = rep.extras.reduce((a, e) => a + SIZES[e.size][0] * (e.works === 'yes' ? 1 : 0.5), 0);
  const broken = Object.keys(CAPS).filter((id) => rep.checks[id].answer === 'no'), withBonus = PROMPTS[promptId].bonus;
  let percent = null;
  if (opt) {
    percent = 100 * (mechanics + visual + opt.total + (withBonus ? Math.min(bonusRaw, BONUS_MAX) : 0)) / (30 + (withBonus ? BONUS_MAX : 0));
    percent = Math.min(percent, ...broken.map((id) => CAPS[id]));
    percent = Math.round(percent);
  }
  return {
    percent, broken,
    mechanics, visual, optimization: opt?.total ?? null, opt,
    base: opt ? mechanics + visual + opt.total : null, bonusRaw, bonusCounts: PROMPTS[promptId].bonus,
    untested: CHECKS.filter(([id]) => rep.checks[id].answer === 'untested').map(([id]) => id),
  };
}
