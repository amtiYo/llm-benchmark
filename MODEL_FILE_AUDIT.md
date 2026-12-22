# Аудит соответствия моделей и HTML-результатов

Проверено: 2026-12-22 по Claude Sheet «Model Board» (<https://claude.ai/artifact/BnRArsDXGpNWh65T75Ugqr>), лист `Leaderboard`, ревизия 92.
До 2026-12-08 источником истины была Google-таблица «Performance Model Ranking»; при переезде все 282 строки тогдашней таблицы перенесены без изменений (модель, вендор, время, промпт сверены построчно).

## Где что лежит в Model Board

Лист `Leaderboard`, шапка в строках 1–2 (закреплены), модели с 3-й строки. Вендоры идут по алфавиту, внутри вендора строки по номеру версии, затем по силе модели (от слабой к сильной), затем по effort по возрастанию.

| Столбец | Что |
|---|---|
| A | модель |
| B | вендор (выпадающий список) |
| C | Overall: среднее по Score трёх прогонов, формула |
| D | Run A, Prompt |
| E | Run A, Time |
| F, G, H | Run A, Impression, Depth, Reliability: баллы судьи, 0–100 |
| I | Run A, Walking: `OK` или `Broken` по скрипту ходьбы |
| J | Run A, Adjust: поправка человека в баллах, прибавляется в конце |
| K | Run A, Score, формула |
| L–Q | Run B: Prompt, Time, Mechanics, Visual, Optim. (каждая до 12), Score (формула, сумма / 36) |
| R–W | Run C, те же поля, что у Run B |

Run A оценивает автоматический судья: `Score = (0,7 × Impression + 0,2 × Depth + 0,1 × Reliability) × (0,5, если Broken) + Adjust`. Как он работает и как его запускать: [tools/judge/README.md](tools/judge/README.md). До 2026-12-19 у Run A были те же Mechanics / Visual / Optim., что и у Run B.

Лист `Scoring`: эти же правила коротко, рядом с баллами.

Лист `Prompts`: тексты промптов A-P1/A-P2/A-P3 и счётчик, сколько раз каждый использован.

Время — длительность `мм:сс`, минуты не переходят в часы: 86:41 — это 1 ч 26 мин 41 с.

## Правила

1. Одна строка модели в `Leaderboard` = один HTML-файл в `Результаты моделей/<вендор>/`. Количество строк и файлов должно совпадать, у каждого своя пара.
2. Если в файле есть контент — в столбце `E` (Run A → Time) обязано стоять время.
3. Если время пусто — файл обязан существовать и иметь размер 0 байт (плейсхолдер, модель не запущена).
4. Расхождение в любую сторону (контент без времени / время без контента) — обнуляем оба варианта: файл в 0 байт, ячейку времени очищаем.
5. Коммиты: один файл — один коммит, `results(<вендор>): add|update|rename|remove|reset <slug>`.
6. Run B и дальше (промпты `B-*`): результат — папка проекта `Результаты моделей/<вендор>/<slug>/<prompt-id>/` рядом с HTML Run A, например `openai/gpt/gpt-6-3-astra-max/B-P1/`. В репо только исходники: без `Binaries`, `DerivedDataCache`, `Intermediate`, `Saved`, `*.app` и `Tools/Art` (исходные загрузки, их скачивает скрипт модели). Список исключений — `STORE_EXCLUDES` в `tools/neutral-run.sh`, раннер копирует папку сам. Готовое приложение — zip в GitHub Release с тегом `b-p1-<slug>`, описание по шаблону `Шаблоны/Релиз Run B.md`. Папка проекта — один коммит `results(<вендор>): add <slug> B-P1`. Правила 1–4 про пары «строка = HTML» относятся только к Run A.

## Итог

| Показатель | Значение |
|---|---:|
| Строк в таблице | 291 |
| HTML-файлов на диске | 291 |
| Корректные непустые результаты | 276 |
| Корректные плейсхолдеры (0 байт) | 15 |
| Контент без времени | 0 |
| Время без контента | 0 |
| Строк без файла | 0 |
| Файлов без строки | 0 |
| **Нарушений правила** | **0** |

## Нормализация имён

Название в столбце A пишется так, как его пишет вендор: Kimi K3, MiniMax M3, MiMo V2.6, DeepSeek V3.2, GLM 4.6V, размеры с заглавной B (27B, 397B A17B). Effort: если у модели одна строка без суффикса, это максимальный уровень; если рядом есть строки с суффиксами, строка без суффикса означает минимальный уровень (none или low).

Имя файла = имя модели в нижнем регистре, точки и пробелы → дефисы, скобки убираются. Исключения:

- `DeepSeek V3` → `deepseek/deepseek-3.html` (прямое имя было бы `deepseek-v3.html`)
- `DeepSeek V3.2` → `deepseek/deepseek-3-2.html` (прямое имя было бы `deepseek-v3-2.html`)
- `DeepSeek V3.2 DeepThink` → `deepseek/deepseek-3-2-thinking.html` (прямое имя было бы `deepseek-v3-2-deepthink.html`)
- `KAT Coder 2.5 Air` → `kwaipilot/kat-coder-air-v2.5.html` (прямое имя было бы `kat-coder-2-5-air.html`)
- `Mistral Large 4` → `mistral/mistral-large-4-0.html` (прямое имя было бы `mistral-large-4.html`)

Вендор в таблице ≠ имя папки: Google → `google-deepmind` (подпапки `gemini/`, `gemma/`), Z.ai → `z-ai`, Nex AGI → `nex-agi`; у OpenAI подпапки `gpt/`, `codex/`, `gpt-oss/`. Остальные папки — имя вендора в нижнем регистре.

## Все модели и их файлы

| Строка | Вендор | Модель | Time A | HTML-файл | Размер | Состояние |
|---:|---|---|---|---|---:|---|
| 3 | Alibaba | Qwen3 VL 235B A22B | 3:46 | `alibaba/qwen3-vl-235b-a22b.html` | 38063 | READY |
| 4 | Alibaba | Qwen3 VL 235B A22B Thinking | 6:00 | `alibaba/qwen3-vl-235b-a22b-thinking.html` | 38704 | READY |
| 5 | Alibaba | Qwen3 Coder Next | 0:52 | `alibaba/qwen3-coder-next.html` | 39890 | READY |
| 6 | Alibaba | Qwen3 Coder Plus | 1:52 | `alibaba/qwen3-coder-plus.html` | 50847 | READY |
| 7 | Alibaba | Qwen3 Max | 3:35 | `alibaba/qwen3-max.html` | 41066 | READY |
| 8 | Alibaba | Qwen3 Max Thinking | 4:50 | `alibaba/qwen3-max-thinking.html` | 43447 | READY |
| 9 | Alibaba | Qwen3.5 9B | 1:29 | `alibaba/qwen3-5-9b.html` | 16152 | READY |
| 10 | Alibaba | Qwen3.5 27B | 0:59 | `alibaba/qwen3-5-27b.html` | 28063 | READY |
| 11 | Alibaba | Qwen3.5 397B A17B | 2:52 | `alibaba/qwen3-5-397b-a17b.html` | 38821 | READY |
| 12 | Alibaba | Qwen3.6 27B | 1:06 | `alibaba/qwen3-6-27b.html` | 23199 | READY |
| 13 | Alibaba | Qwen3.6 27B Thinking | 2:45 | `alibaba/qwen3-6-27b-thinking.html` | 56526 | READY |
| 14 | Alibaba | Qwen3.6 Plus | 2:18 | `alibaba/qwen3-6-plus.html` | 33447 | READY |
| 15 | Alibaba | Qwen3.6 Plus Thinking | 2:53 | `alibaba/qwen3-6-plus-thinking.html` | 46273 | READY |
| 16 | Alibaba | Qwen3.6 Max | 1:39 | `alibaba/qwen3-6-max.html` | 24568 | READY |
| 17 | Alibaba | Qwen3.6 Max Thinking | 4:50 | `alibaba/qwen3-6-max-thinking.html` | 56660 | READY |
| 18 | Alibaba | Qwen3.7 Max | 10:46 | `alibaba/qwen3-7-max.html` | 29957 | READY |
| 19 | Alibaba | Qwen3.8 Flash | 62:31 | `alibaba/qwen3-8-flash.html` | 104513 | READY |
| 20 | Alibaba | Qwen3.8 Max | 173:09 | `alibaba/qwen3-8-max.html` | 115166 | READY |
| 21 | Alibaba | Qwen4 35B A3B | 9:53 | `alibaba/qwen4-35b-a3b.html` | 60482 | READY |
| 22 | Alibaba | Qwen4 Max | 47:19 | `alibaba/qwen4-max.html` | 114563 | READY |
| 23 | Amazon | Ergo 1.0 | 25:47 | `amazon/ergo-1-0.html` | 97512 | READY |
| 24 | Anthropic | Claude Sonnet 4 | 1:37 | `anthropic/claude-sonnet-4.html` | 42480 | READY |
| 25 | Anthropic | Claude Sonnet 4 Thinking | 2:00 | `anthropic/claude-sonnet-4-thinking.html` | 32770 | READY |
| 26 | Anthropic | Claude Haiku 4.5 | 0:33 | `anthropic/claude-haiku-4-5.html` | 20049 | READY |
| 27 | Anthropic | Claude Haiku 4.5 Thinking | 0:42 | `anthropic/claude-haiku-4-5-thinking.html` | 19271 | READY |
| 28 | Anthropic | Claude Sonnet 4.5 | 1:27 | `anthropic/claude-sonnet-4-5.html` | 18045 | READY |
| 29 | Anthropic | Claude Sonnet 4.5 Thinking | 1:55 | `anthropic/claude-sonnet-4-5-thinking.html` | 28696 | READY |
| 30 | Anthropic | Claude Opus 4.5 | 4:32 | `anthropic/claude-opus-4-5.html` | 47952 | READY |
| 31 | Anthropic | Claude Opus 4.5 Thinking | 4:37 | `anthropic/claude-opus-4-5-thinking.html` | 56314 | READY |
| 32 | Anthropic | Claude Sonnet 4.6 Low | 2:58 | `anthropic/claude-sonnet-4-6-low.html` | 37064 | READY |
| 33 | Anthropic | Claude Sonnet 4.6 Medium | 9:21 | `anthropic/claude-sonnet-4-6-medium.html` | 22934 | READY |
| 34 | Anthropic | Claude Sonnet 4.6 High | 45:29 | `anthropic/claude-sonnet-4-6-high.html` | 28393 | READY |
| 35 | Anthropic | Claude Opus 4.6 Low | 7:57 | `anthropic/claude-opus-4-6-low.html` | 31759 | READY |
| 36 | Anthropic | Claude Opus 4.6 Medium | 9:59 | `anthropic/claude-opus-4-6-medium.html` | 18716 | READY |
| 37 | Anthropic | Claude Opus 4.6 Max | 10:22 | `anthropic/claude-opus-4-6-max.html` | 20322 | READY |
| 38 | Anthropic | Claude Opus 4.7 Low | 4:02 | `anthropic/claude-opus-4-7-low.html` | 20053 | READY |
| 39 | Anthropic | Claude Opus 4.7 Medium | 7:11 | `anthropic/claude-opus-4-7-medium.html` | 68851 | READY |
| 40 | Anthropic | Claude Opus 4.7 Max | 29:35 | `anthropic/claude-opus-4-7-max.html` | 35524 | READY |
| 41 | Anthropic | Claude Opus 4.8 Low | 4:24 | `anthropic/claude-opus-4-8-low.html` | 37408 | READY |
| 42 | Anthropic | Claude Opus 4.8 Medium | 12:16 | `anthropic/claude-opus-4-8-medium.html` | 74148 | READY |
| 43 | Anthropic | Claude Opus 4.8 Max | 24:58 | `anthropic/claude-opus-4-8-max.html` | 31207 | READY |
| 44 | Anthropic | Claude Sonnet 5 Low | 1:15 | `anthropic/claude-sonnet-5-low.html` | 22997 | READY |
| 45 | Anthropic | Claude Sonnet 5 High | 8:56 | `anthropic/claude-sonnet-5-high.html` | 28245 | READY |
| 46 | Anthropic | Claude Sonnet 5 Max | 61:20 | `anthropic/claude-sonnet-5-max.html` | 19755 | READY |
| 47 | Anthropic | Claude Sonnet 5 Ultracode | 72:07 | `anthropic/claude-sonnet-5-ultracode.html` | 32161 | READY |
| 48 | Anthropic | Claude Opus 5 Low | 17:00 | `anthropic/claude-opus-5-low.html` | 72524 | READY |
| 49 | Anthropic | Claude Opus 5 Medium | 38:22 | `anthropic/claude-opus-5-medium.html` | 127105 | READY |
| 50 | Anthropic | Claude Opus 5 Max | 50:00 | `anthropic/claude-opus-5-max.html` | 178224 | READY |
| 51 | Anthropic | Claude Opus 5 Ultracode | 73:00 | `anthropic/claude-opus-5-ultracode.html` | 223963 | READY |
| 52 | Anthropic | Claude Fable 5 Max | 37:47 | `anthropic/claude-fable-5-max.html` | 27144 | READY |
| 53 | Anthropic | Claude Fable 5 Ultracode | 314:18 | `anthropic/claude-fable-5-ultracode.html` | 235917 | READY |
| 54 | Anthropic | Claude Fable 5.1 Low | пусто | `anthropic/claude-fable-5-1-low.html` | 0 | PLACEHOLDER |
| 55 | Anthropic | Claude Fable 5.1 Medium | пусто | `anthropic/claude-fable-5-1-medium.html` | 0 | PLACEHOLDER |
| 56 | Anthropic | Claude Fable 5.1 Max | 76:48 | `anthropic/claude-fable-5-1-max.html` | 151643 | READY |
| 57 | Anthropic | Claude Fable 5.2 Low | 21:00 | `anthropic/claude-fable-5-2-low.html` | 85404 | READY |
| 58 | Anthropic | Claude Fable 5.2 Medium | 25:00 | `anthropic/claude-fable-5-2-medium.html` | 93002 | READY |
| 59 | Anthropic | Claude Fable 5.2 Max | 118:00 | `anthropic/claude-fable-5-2-max.html` | 160043 | READY |
| 60 | Anthropic | Claude Haiku 5.5 Low | 13:10 | `anthropic/claude-haiku-5-5-low.html` | 33316 | READY |
| 61 | Anthropic | Claude Haiku 5.5 High | 57:34 | `anthropic/claude-haiku-5-5-high.html` | 90769 | READY |
| 62 | Anthropic | Claude Haiku 5.5 Max | 135:26 | `anthropic/claude-haiku-5-5-max.html` | 139042 | READY |
| 63 | Anthropic | Claude Haiku 5.5 Ultracode | 369:57 | `anthropic/claude-haiku-5-5-ultracode.html` | 211019 | READY |
| 64 | Anthropic | Claude Sonnet 5.5 Low | 11:35 | `anthropic/claude-sonnet-5-5-low.html` | 64885 | READY |
| 65 | Anthropic | Claude Sonnet 5.5 High | 85:01 | `anthropic/claude-sonnet-5-5-high.html` | 323505 | READY |
| 66 | Anthropic | Claude Sonnet 5.5 Max | 176:22 | `anthropic/claude-sonnet-5-5-max.html` | 404290 | READY |
| 67 | Anthropic | Claude Opus 5.5 Low | 9:17 | `anthropic/claude-opus-5-5-low.html` | 50243 | READY |
| 68 | Anthropic | Claude Opus 5.5 Medium | 51:07 | `anthropic/claude-opus-5-5-medium.html` | 231116 | READY |
| 69 | Anthropic | Claude Opus 5.5 Max | 120:58 | `anthropic/claude-opus-5-5-max.html` | 377719 | READY |
| 70 | Anthropic | Claude Sonnet 5.6 Low | 8:22 | `anthropic/claude-sonnet-5-6-low.html` | 111352 | READY |
| 71 | Anthropic | Claude Sonnet 5.6 High | 18:26 | `anthropic/claude-sonnet-5-6-high.html` | 202229 | READY |
| 72 | Anthropic | Claude Sonnet 5.6 Max | 68:00 | `anthropic/claude-sonnet-5-6-max.html` | 314946 | READY |
| 73 | Anthropic | Claude Opus 5.6 Low | 27:30 | `anthropic/claude-opus-5-6-low.html` | 225412 | READY |
| 74 | Anthropic | Claude Opus 5.6 Medium | 29:19 | `anthropic/claude-opus-5-6-medium.html` | 247303 | READY |
| 75 | Anthropic | Claude Opus 5.6 Extra High | пусто | `anthropic/claude-opus-5-6-extra-high.html` | 0 | PLACEHOLDER |
| 76 | Anthropic | Claude Opus 5.6 Max | 106:01 | `anthropic/claude-opus-5-6-max.html` | 563944 | READY |
| 77 | Baidu | ERNIE 4.5 Turbo Thinking | 2:27 | `baidu/ernie-4-5-turbo-thinking.html` | 19234 | READY |
| 78 | Baidu | ERNIE X1.1 Thinking | 4:06 | `baidu/ernie-x1-1-thinking.html` | 15196 | READY |
| 79 | Baidu | ERNIE 5 Thinking | 4:14 | `baidu/ernie-5-thinking.html` | 31377 | READY |
| 80 | Cursor | Composer 1 | 0:25 | `cursor/composer-1.html` | 29571 | READY |
| 81 | Cursor | Composer 2.5 | 1:45 | `cursor/composer-2-5.html` | 33823 | READY |
| 82 | DeepSeek | DeepSeek V3 | 0:35 | `deepseek/deepseek-3.html` | 8915 | READY |
| 83 | DeepSeek | DeepSeek V3.2 | 5:34 | `deepseek/deepseek-3-2.html` | 46903 | READY |
| 84 | DeepSeek | DeepSeek V3.2 DeepThink | 5:20 | `deepseek/deepseek-3-2-thinking.html` | 47386 | READY |
| 85 | DeepSeek | DeepSeek V4 Flash | 72:27 | `deepseek/deepseek-v4-flash.html` | 98919 | READY |
| 86 | DeepSeek | DeepSeek V4.1 Flash | 94:43 | `deepseek/deepseek-v4-1-flash.html` | 191362 | READY |
| 87 | DeepSeek | DeepSeek V4.1 Flash 1214 | 100:02 | `deepseek/deepseek-v4-1-flash-1214.html` | 984824 | READY |
| 88 | Google | Gemini 2 Flash | 0:24 | `google-deepmind/gemini/gemini-2-flash.html` | 14135 | READY |
| 89 | Google | Gemini 2.5 Flash | 0:15 | `google-deepmind/gemini/gemini-2-5-flash.html` | 14874 | READY |
| 90 | Google | Gemini 2.5 Pro | 0:52 | `google-deepmind/gemini/gemini-2-5-pro.html` | 17364 | READY |
| 91 | Google | Gemma 3 27B | 1:11 | `google-deepmind/gemma/gemma-3-27b.html` | 8988 | READY |
| 92 | Google | Gemma 4 31B | 2:57 | `google-deepmind/gemma/gemma-4-31b.html` | 19572 | READY |
| 93 | Google | Gemini 3 Flash Minimal | 0:22 | `google-deepmind/gemini/gemini-3-flash-minimal.html` | 12727 | READY |
| 94 | Google | Gemini 3 Flash High | 0:28 | `google-deepmind/gemini/gemini-3-flash-high.html` | 13869 | READY |
| 95 | Google | Gemini 3 Pro Low | 0:56 | `google-deepmind/gemini/gemini-3-pro-low.html` | 20225 | READY |
| 96 | Google | Gemini 3 Pro High | 1:14 | `google-deepmind/gemini/gemini-3-pro-high.html` | 18390 | READY |
| 97 | Google | Gemini 3.1 Flash Lite Minimal | 0:08 | `google-deepmind/gemini/gemini-3-1-flash-lite-minimal.html` | 7560 | READY |
| 98 | Google | Gemini 3.1 Flash Lite High | 0:15 | `google-deepmind/gemini/gemini-3-1-flash-lite-high.html` | 8672 | READY |
| 99 | Google | Gemini 3.1 Pro Low | 1:00 | `google-deepmind/gemini/gemini-3-1-pro-low.html` | 20759 | READY |
| 100 | Google | Gemini 3.1 Pro Medium | 1:51 | `google-deepmind/gemini/gemini-3-1-pro-medium.html` | 21635 | READY |
| 101 | Google | Gemini 3.1 Pro High | 2:30 | `google-deepmind/gemini/gemini-3-1-pro-high.html` | 24523 | READY |
| 102 | Google | Gemini 3.5 Flash Lite Low | 0:22 | `google-deepmind/gemini/gemini-3-5-flash-lite-low.html` | 32083 | READY |
| 103 | Google | Gemini 3.5 Flash Lite Medium | 0:33 | `google-deepmind/gemini/gemini-3-5-flash-lite-medium.html` | 38054 | READY |
| 104 | Google | Gemini 3.5 Flash Lite High | 0:37 | `google-deepmind/gemini/gemini-3-5-flash-lite-high.html` | 51108 | READY |
| 105 | Google | Gemini 3.5 Flash Minimal | 0:31 | `google-deepmind/gemini/gemini-3-5-flash-minimal.html` | 36716 | READY |
| 106 | Google | Gemini 3.5 Flash Medium | 1:42 | `google-deepmind/gemini/gemini-3-5-flash-medium.html` | 40879 | READY |
| 107 | Google | Gemini 3.5 Flash High | 2:22 | `google-deepmind/gemini/gemini-3-5-flash-high.html` | 51064 | READY |
| 108 | Google | Gemini 3.6 Flash Low | 0:50 | `google-deepmind/gemini/gemini-3-6-flash-low.html` | 48339 | READY |
| 109 | Google | Gemini 3.6 Flash Medium | 1:11 | `google-deepmind/gemini/gemini-3-6-flash-medium.html` | 53487 | READY |
| 110 | Google | Gemini 3.6 Flash High | 0:43 | `google-deepmind/gemini/gemini-3-6-flash-high.html` | 63221 | READY |
| 111 | Google | Gemini 3.7 Flash Low | 0:59 | `google-deepmind/gemini/gemini-3-7-flash-low.html` | 103411 | READY |
| 112 | Google | Gemini 3.7 Flash Medium | 1:03 | `google-deepmind/gemini/gemini-3-7-flash-medium.html` | 105103 | READY |
| 113 | Google | Gemini 3.7 Flash High | 2:15 | `google-deepmind/gemini/gemini-3-7-flash-high.html` | 114511 | READY |
| 114 | Google | Gemini 3.8 Flash Low | 1:07 | `google-deepmind/gemini/gemini-3-8-flash-low.html` | 58626 | READY |
| 115 | Google | Gemini 3.8 Flash Medium | 6:20 | `google-deepmind/gemini/gemini-3-8-flash-medium.html` | 137294 | READY |
| 116 | Google | Gemini 3.8 Flash High | 8:13 | `google-deepmind/gemini/gemini-3-8-flash-high.html` | 132085 | READY |
| 117 | Google | Gemini 4 Hydrogen Extra High | 12:20 | `google-deepmind/gemini/gemini-4-hydrogen-extra-high.html` | 235669 | READY |
| 118 | Google | Gemini Helium Low | 1:48 | `google-deepmind/gemini/gemini-helium-low.html` | 86660 | READY |
| 119 | Google | Gemini Helium High | 4:56 | `google-deepmind/gemini/gemini-helium-high.html` | 191813 | READY |
| 120 | Google | Gemini Helium Extra High | 8:10 | `google-deepmind/gemini/gemini-helium-extra-high.html` | 277477 | READY |
| 121 | Google | Gemini 4 Neon Low | 5:52 | `google-deepmind/gemini/gemini-4-neon-low.html` | 103166 | READY |
| 122 | Google | Gemini 4 Neon High | 11:48 | `google-deepmind/gemini/gemini-4-neon-high.html` | 191913 | READY |
| 123 | Google | Gemini 4 Neon Extra High | 26:46 | `google-deepmind/gemini/gemini-4-neon-extra-high.html` | 286365 | READY |
| 124 | Google | Gemini 4 Carbon Low | 9:19 | `google-deepmind/gemini/gemini-4-carbon-low.html` | 184696 | READY |
| 125 | Google | Gemini 4 Carbon High | 25:52 | `google-deepmind/gemini/gemini-4-carbon-high.html` | 235944 | READY |
| 126 | Hunyuan | Hy4 Flash | 17:52 | `hunyuan/hy4-flash.html` | 77177 | READY |
| 127 | Hunyuan | Hy4 | пусто | `hunyuan/hy4.html` | 0 | PLACEHOLDER |
| 128 | Inception | Mercury 2 | 0:03 | `inception/mercury-2.html` | 12151 | READY |
| 129 | Inception | Mercury 2 High | 0:13 | `inception/mercury-2-high.html` | 12005 | READY |
| 130 | inclusionAI | Ling 3.2 Flash | пусто | `inclusionai/ling-3-2-flash.html` | 0 | PLACEHOLDER |
| 131 | inclusionAI | Ling 3.2 Air | пусто | `inclusionai/ling-3-2-air.html` | 0 | PLACEHOLDER |
| 132 | Kimi | Kimi K2 Thinking | 4:27 | `kimi/kimi-k2-thinking.html` | 41436 | READY |
| 133 | Kimi | Kimi K2.5 | 1:33 | `kimi/kimi-k2-5.html` | 31916 | READY |
| 134 | Kimi | Kimi K2.5 Thinking | 1:37 | `kimi/kimi-k2-5-thinking.html` | 32065 | READY |
| 135 | Kimi | Kimi K2.7 Code | 1:00 | `kimi/kimi-k2-7-code.html` | 38789 | READY |
| 136 | Kimi | Kimi K3 | 23:48 | `kimi/kimi-k3.html` | 93864 | READY |
| 137 | Kimi | Kimi K3.1 Pro | пусто | `kimi/kimi-k3-1-pro.html` | 0 | PLACEHOLDER |
| 138 | Kwaipilot | KAT Coder 2.5 Air | 1:29 | `kwaipilot/kat-coder-air-v2.5.html` | 42122 | READY |
| 139 | Meituan | LongCat 2.0 | 10:44 | `meituan/longcat-2-0.html` | 34629 | READY |
| 140 | Meta | Muse Ember 1.1 | 11:15 | `meta/muse-ember-1-1.html` | 145275 | READY |
| 141 | Meta | Muse Spark 1.3 | 5:14 | `meta/muse-spark-1-3.html` | 69048 | READY |
| 142 | Meta | Muse Glimmer 1.5 | пусто | `meta/muse-glimmer-1-5.html` | 0 | PLACEHOLDER |
| 143 | MiniMax | MiniMax M2.5 | 1:17 | `minimax/minimax-m2-5.html` | 25295 | READY |
| 144 | MiniMax | MiniMax M2.7 | 3:39 | `minimax/minimax-m2-7.html` | 61220 | READY |
| 145 | MiniMax | MiniMax M3.1 Flash | 99:19 | `minimax/minimax-m3-1-flash.html` | 238128 | READY |
| 146 | MiniMax | MiniMax M4 | пусто | `minimax/minimax-m4.html` | 0 | PLACEHOLDER |
| 147 | Mistral | Devstral 2 | 1:50 | `mistral/devstral-2.html` | 71326 | READY |
| 148 | Mistral | Ministral 3 14B | 1:53 | `mistral/ministral-3-14b.html` | 56827 | READY |
| 149 | Mistral | Mistral Large 3 | 1:32 | `mistral/mistral-large-3.html` | 42490 | READY |
| 150 | Mistral | Mistral Medium 3.1 | 1:26 | `mistral/mistral-medium-3-1.html` | 72655 | READY |
| 151 | Mistral | Mistral Medium 3.5 | 0:51 | `mistral/mistral-medium-3-5.html` | 48412 | READY |
| 152 | Mistral | Mistral Small 4 | 1:10 | `mistral/mistral-small-4.html` | 79328 | READY |
| 153 | Mistral | Mistral Large 4 | 13:47 | `mistral/mistral-large-4-0.html` | 75485 | READY |
| 154 | Mistral | Mistral 5 Nano | 8:26 | `mistral/mistral-5-nano.html` | 66835 | READY |
| 155 | Mistral | Mistral 5 Flash | 11:19 | `mistral/mistral-5-flash.html` | 94167 | READY |
| 156 | Nex AGI | Nex N2 Pro | 8:57 | `nex-agi/nex-n2-pro.html` | 51163 | READY |
| 157 | NVIDIA | Nemotron 3 Nano | 0:52 | `nvidia/nemotron-3-nano.html` | 23136 | READY |
| 158 | NVIDIA | Nemotron 3 Super | 2:32 | `nvidia/nemotron-3-super.html` | 23911 | READY |
| 159 | NVIDIA | Nemotron 3 Ultra | 14:58 | `nvidia/nemotron-3-ultra.html` | 77384 | READY |
| 160 | NVIDIA | Nemotron 3.5 Lightning | 4:30 | `nvidia/nemotron-3-5-lightning.html` | 52468 | READY |
| 161 | NVIDIA | Nemotron 3.5 Super VL | 11:10 | `nvidia/nemotron-3-5-super-vl.html` | 56328 | READY |
| 162 | OpenAI | GPT OSS 120B | 1:12 | `openai/gpt-oss/gpt-oss-120b.html` | 10698 | READY |
| 163 | OpenAI | GPT 4o | 0:23 | `openai/gpt/gpt-4o.html` | 8497 | READY |
| 164 | OpenAI | o3 | 0:50 | `openai/gpt/o3.html` | 7617 | READY |
| 165 | OpenAI | GPT 4.1 | 1:10 | `openai/gpt/gpt-4-1.html` | 6477 | READY |
| 166 | OpenAI | GPT 5 | 0:20 | `openai/gpt/gpt-5.html` | 7316 | READY |
| 167 | OpenAI | GPT 5 High | 1:13 | `openai/gpt/gpt-5-high.html` | 22022 | READY |
| 168 | OpenAI | GPT 5.1 | 0:57 | `openai/gpt/gpt-5-1.html` | 16040 | READY |
| 169 | OpenAI | GPT 5.1 High | 3:44 | `openai/gpt/gpt-5-1-high.html` | 23981 | READY |
| 170 | OpenAI | Codex 5.1 Max Medium | 2:50 | `openai/codex/codex-5-1-max-medium.html` | 21814 | READY |
| 171 | OpenAI | Codex 5.1 Max Extra High | 2:20 | `openai/codex/codex-5-1-max-extra-high.html` | 20367 | READY |
| 172 | OpenAI | GPT 5.2 | 1:11 | `openai/gpt/gpt-5-2.html` | 8021 | READY |
| 173 | OpenAI | GPT 5.2 High | 5:12 | `openai/gpt/gpt-5-2-high.html` | 32828 | READY |
| 174 | OpenAI | GPT 5.2 Pro | 11:46 | `openai/gpt/gpt-5-2-pro.html` | 39022 | READY |
| 175 | OpenAI | Codex 5.2 Medium | 2:19 | `openai/codex/codex-5-2-medium.html` | 14404 | READY |
| 176 | OpenAI | Codex 5.2 Extra High | 11:55 | `openai/codex/codex-5-2-extra-high.html` | 27813 | READY |
| 177 | OpenAI | GPT 5.3 | 0:23 | `openai/gpt/gpt-5-3.html` | 8869 | READY |
| 178 | OpenAI | Codex 5.3 Low | 2:45 | `openai/codex/codex-5-3-low.html` | 23210 | READY |
| 179 | OpenAI | Codex 5.3 Medium | 4:23 | `openai/codex/codex-5-3-medium.html` | 23014 | READY |
| 180 | OpenAI | Codex 5.3 Extra High | 21:10 | `openai/codex/codex-5-3-extra-high.html` | 42273 | READY |
| 181 | OpenAI | GPT 5.4 Nano | 1:06 | `openai/gpt/gpt-5-4-nano.html` | 46636 | READY |
| 182 | OpenAI | GPT 5.4 Nano Medium | 1:07 | `openai/gpt/gpt-5-4-nano-medium.html` | 47079 | READY |
| 183 | OpenAI | GPT 5.4 Mini | 0:16 | `openai/gpt/gpt-5-4-mini.html` | 19536 | READY |
| 184 | OpenAI | GPT 5.4 Mini Medium | 5:01 | `openai/gpt/gpt-5-4-mini-medium.html` | 36628 | READY |
| 185 | OpenAI | GPT 5.4 Mini Extra High | 42:20 | `openai/gpt/gpt-5-4-mini-extra-high.html` | 80328 | READY |
| 186 | OpenAI | GPT 5.4 | 1:14 | `openai/gpt/gpt-5-4.html` | 30076 | READY |
| 187 | OpenAI | GPT 5.4 Low | 4:08 | `openai/gpt/gpt-5-4-low.html` | 32392 | READY |
| 188 | OpenAI | GPT 5.4 Medium | 4:33 | `openai/gpt/gpt-5-4-medium.html` | 31582 | READY |
| 189 | OpenAI | GPT 5.4 Extra High | 21:56 | `openai/gpt/gpt-5-4-extra-high.html` | 48443 | READY |
| 190 | OpenAI | GPT 5.4 Pro | 42:00 | `openai/gpt/gpt-5-4-pro.html` | 712004 | READY |
| 191 | OpenAI | GPT 5.5 | 0:43 | `openai/gpt/gpt-5-5.html` | 26806 | READY |
| 192 | OpenAI | GPT 5.5 Low | 1:34 | `openai/gpt/gpt-5-5-low.html` | 14518 | READY |
| 193 | OpenAI | GPT 5.5 Medium | 3:06 | `openai/gpt/gpt-5-5-medium.html` | 21943 | READY |
| 194 | OpenAI | GPT 5.5 Extra High | 4:10 | `openai/gpt/gpt-5-5-extra-high.html` | 35595 | READY |
| 195 | OpenAI | GPT 5.5 Pro | 13:23 | `openai/gpt/gpt-5-5-pro.html` | 25120 | READY |
| 196 | OpenAI | GPT 5.6 Luna | 0:13 | `openai/gpt/gpt-5-6-luna.html` | 9889 | READY |
| 197 | OpenAI | GPT 5.6 Luna Medium | 2:59 | `openai/gpt/gpt-5-6-luna-medium.html` | 16261 | READY |
| 198 | OpenAI | GPT 5.6 Luna Extra High | 12:08 | `openai/gpt/gpt-5-6-luna-extra-high.html` | 39241 | READY |
| 199 | OpenAI | GPT 5.6 Luna Pro | 11:14 | `openai/gpt/gpt-5-6-luna-pro.html` | 41318 | READY |
| 200 | OpenAI | GPT 5.6 Terra Medium | 3:49 | `openai/gpt/gpt-5-6-terra-medium.html` | 13247 | READY |
| 201 | OpenAI | GPT 5.6 Terra Ultra | 14:57 | `openai/gpt/gpt-5-6-terra-ultra.html` | 45661 | READY |
| 202 | OpenAI | GPT 5.6 Sol | 8:58 | `openai/gpt/gpt-5-6-sol.html` | 33368 | READY |
| 203 | OpenAI | GPT 5.6 Sol Medium | 6:18 | `openai/gpt/gpt-5-6-sol-medium.html` | 18054 | READY |
| 204 | OpenAI | GPT 5.6 Sol Extra High | 9:49 | `openai/gpt/gpt-5-6-sol-extra-high.html` | 50085 | READY |
| 205 | OpenAI | GPT 5.6 Sol Max | 26:40 | `openai/gpt/gpt-5-6-sol-max.html` | 120357 | READY |
| 206 | OpenAI | GPT 5.6 Sol Ultra | 23:08 | `openai/gpt/gpt-5-6-sol-ultra.html` | 74921 | READY |
| 207 | OpenAI | GPT 5.6 Sol Pro | 26:48 | `openai/gpt/gpt-5-6-sol-pro.html` | 89321 | READY |
| 208 | OpenAI | GPT 6 Luna | 3:19 | `openai/gpt/gpt-6-luna.html` | 23585 | READY |
| 209 | OpenAI | GPT 6 Luna Medium | 6:19 | `openai/gpt/gpt-6-luna-medium.html` | 28538 | READY |
| 210 | OpenAI | GPT 6 Luna Extra High | 11:52 | `openai/gpt/gpt-6-luna-extra-high.html` | 711620 | READY |
| 211 | OpenAI | GPT 6 Luna Max | 41:52 | `openai/gpt/gpt-6-luna-max.html` | 749322 | READY |
| 212 | OpenAI | GPT 6 Sol | 5:24 | `openai/gpt/gpt-6-sol.html` | 1311147 | READY |
| 213 | OpenAI | GPT 6 Sol Medium | 11:46 | `openai/gpt/gpt-6-sol-medium.html` | 1387510 | READY |
| 214 | OpenAI | GPT 6 Sol Extra High | 29:47 | `openai/gpt/gpt-6-sol-extra-high.html` | 56351 | READY |
| 215 | OpenAI | GPT 6 Sol Max | 30:49 | `openai/gpt/gpt-6-sol-max.html` | 1332426 | READY |
| 216 | OpenAI | GPT 6 Sol Ultra | 29:38 | `openai/gpt/gpt-6-sol-ultra.html` | 57865 | READY |
| 217 | OpenAI | GPT 6 Astra | 17:37 | `openai/gpt/gpt-6-astra.html` | 1355194 | READY |
| 218 | OpenAI | GPT 6 Astra Medium | 12:21 | `openai/gpt/gpt-6-astra-medium.html` | 1310896 | READY |
| 219 | OpenAI | GPT 6 Astra Extra High | 31:07 | `openai/gpt/gpt-6-astra-extra-high.html` | 759705 | READY |
| 220 | OpenAI | GPT 6 Astra Max | 50:17 | `openai/gpt/gpt-6-astra-max.html` | 798950 | READY |
| 221 | OpenAI | GPT 6 Astra Ultra | 27:58 | `openai/gpt/gpt-6-astra-ultra.html` | 784172 | READY |
| 222 | OpenAI | GPT 6 Astra Pro | 30:52 | `openai/gpt/gpt-6-astra-pro.html` | 131116 | READY |
| 223 | OpenAI | GPT 6.1 Terra | 0:48 | `openai/gpt/gpt-6-1-terra.html` | 23192 | READY |
| 224 | OpenAI | GPT 6.1 Terra Medium | 0:58 | `openai/gpt/gpt-6-1-terra-medium.html` | 23472 | READY |
| 225 | OpenAI | GPT 6.1 Terra Extra High | 4:00 | `openai/gpt/gpt-6-1-terra-extra-high.html` | 700720 | READY |
| 226 | OpenAI | GPT 6.1 Terra Max | 11:55 | `openai/gpt/gpt-6-1-terra-max.html` | 671065 | READY |
| 227 | OpenAI | GPT 6.1 Terra Ultra | 5:23 | `openai/gpt/gpt-6-1-terra-ultra.html` | 677904 | READY |
| 228 | OpenAI | GPT 6.1 Sol | 16:58 | `openai/gpt/gpt-6-1-sol.html` | 53815 | READY |
| 229 | OpenAI | GPT 6.1 Sol Medium | 14:44 | `openai/gpt/gpt-6-1-sol-medium.html` | 53862 | READY |
| 230 | OpenAI | GPT 6.1 Sol Extra High | 47:47 | `openai/gpt/gpt-6-1-sol-extra-high.html` | 776199 | READY |
| 231 | OpenAI | GPT 6.1 Sol Max | 83:07 | `openai/gpt/gpt-6-1-sol-max.html` | 121686 | READY |
| 232 | OpenAI | GPT 6.1 Sol Ultra | 48:41 | `openai/gpt/gpt-6-1-sol-ultra.html` | 752896 | READY |
| 233 | OpenAI | GPT 6.2 Sol | 7:13 | `openai/gpt/gpt-6-2-sol.html` | 43170 | READY |
| 234 | OpenAI | GPT 6.2 Sol Medium | 8:02 | `openai/gpt/gpt-6-2-sol-medium.html` | 39439 | READY |
| 235 | OpenAI | GPT 6.2 Sol Extra High | 23:50 | `openai/gpt/gpt-6-2-sol-extra-high.html` | 89426 | READY |
| 236 | OpenAI | GPT 6.2 Sol Max | 30:48 | `openai/gpt/gpt-6-2-sol-max.html` | 130139 | READY |
| 237 | OpenAI | GPT 6.2 Astra | 3:25 | `openai/gpt/gpt-6-2-astra.html` | 18937 | READY |
| 238 | OpenAI | GPT 6.2 Astra Medium | пусто | `openai/gpt/gpt-6-2-astra-medium.html` | 0 | PLACEHOLDER |
| 239 | OpenAI | GPT 6.2 Astra Extra High | пусто | `openai/gpt/gpt-6-2-astra-extra-high.html` | 0 | PLACEHOLDER |
| 240 | OpenAI | GPT 6.2 Astra Max | 92:33 | `openai/gpt/gpt-6-2-astra-max.html` | 195088 | READY |
| 241 | OpenAI | GPT 6.3 Astra | 6:13 | `openai/gpt/gpt-6-3-astra.html` | 741722 | READY |
| 242 | OpenAI | GPT 6.3 Astra Medium | 9:05 | `openai/gpt/gpt-6-3-astra-medium.html` | 532798 | READY |
| 243 | OpenAI | GPT 6.3 Astra Extra High | 23:36 | `openai/gpt/gpt-6-3-astra-extra-high.html` | 607921 | READY |
| 244 | OpenAI | GPT 6.3 Astra Max | 28:16 | `openai/gpt/gpt-6-3-astra-max.html` | 118667 | READY |
| 245 | OpenAI | GPT 6.3 Astra Persistent | пусто | `openai/gpt/gpt-6-3-astra-persistent.html` | 0 | PLACEHOLDER |
| 246 | Poolside | Laguna XS 2.1 | 2:25 | `poolside/laguna-xs-2-1.html` | 29318 | READY |
| 247 | Prime Intellect | INTELLECT-4 | 58:54 | `prime-intellect/intellect-4.html` | 63560 | READY |
| 248 | Recursive | Flint 1.1 | 37:41 | `recursive/flint-1-1.html` | 38268 | READY |
| 249 | StepFun | Step 3.5 Flash | 5:08 | `stepfun/step-3-5-flash.html` | 47212 | READY |
| 250 | StepFun | Step 3.7 Flash | 3:16 | `stepfun/step-3-7-flash.html` | 54292 | READY |
| 251 | StepFun | Step 5 | пусто | `stepfun/step-5.html` | 0 | PLACEHOLDER |
| 252 | Subquadratic | SubQ Savant 1.4 | 86:41 | `subquadratic/subq-savant-1-4.html` | 159769 | READY |
| 253 | Thinking Machines | Inkling 2 Small | 37:16 | `thinking-machines/inkling-2-small.html` | 154061 | READY |
| 254 | Windsurf | SWE-1.5 Fast | 0:14 | `windsurf/swe-1-5-fast.html` | 35408 | READY |
| 255 | Windsurf | SWE-1.5 | 0:57 | `windsurf/swe-1-5.html` | 26301 | READY |
| 256 | Windsurf | SWE-2.0 | 21:16 | `windsurf/swe-2-0.html` | 675207 | READY |
| 257 | xAI | Grok 4 | 1:49 | `xai/grok-4.html` | 15670 | READY |
| 258 | xAI | Grok 4.1 Fast | 0:40 | `xai/grok-4-1-fast.html` | 25927 | READY |
| 259 | xAI | Grok 4.1 Fast Thinking | 2:12 | `xai/grok-4-1-fast-thinking.html` | 28885 | READY |
| 260 | xAI | Grok 4.1 | 0:47 | `xai/grok-4-1.html` | 17002 | READY |
| 261 | xAI | Grok 4.1 Thinking | 4:07 | `xai/grok-4-1-thinking.html` | 18012 | READY |
| 262 | xAI | Grok 4.20 Medium | 1:46 | `xai/grok-4-20-medium.html` | 21887 | READY |
| 263 | xAI | Grok 4.20 Extra High | 1:44 | `xai/grok-4-20-extra-high.html` | 33458 | READY |
| 264 | xAI | Grok Build 0.1 | 3:11 | `xai/grok-build-0-1.html` | 22350 | READY |
| 265 | xAI | Grok 4.5 High | 6:42 | `xai/grok-4-5-high.html` | 58089 | READY |
| 266 | xAI | Grok 4.6 Extra High (OpenCode) | 9:43 | `xai/grok-4-6-extra-high-opencode.html` | 58671 | READY |
| 267 | xAI | Grok 4.6 Extra High (Codex) | 63:28 | `xai/grok-4-6-extra-high-codex.html` | 43921 | READY |
| 268 | xAI | Grok 4.6 Extra High (Grok Build) | 22:49 | `xai/grok-4-6-extra-high-grok-build.html` | 116867 | READY |
| 269 | xAI | Grok 4.7 Low | 14:11 | `xai/grok-4-7-low.html` | 80711 | READY |
| 270 | xAI | Grok 4.7 Medium | 29:49 | `xai/grok-4-7-medium.html` | 130054 | READY |
| 271 | xAI | Grok 4.7 High | 30:04 | `xai/grok-4-7-high.html` | 125030 | READY |
| 272 | xAI | Grok 4.7 Extra High | 43:51 | `xai/grok-4-7-extra-high.html` | 164644 | READY |
| 273 | Xiaomi | MiMo V2 Flash | 0:43 | `xiaomi/mimo-v2-flash.html` | 35345 | READY |
| 274 | Xiaomi | MiMo V2 Omni | 1:30 | `xiaomi/mimo-v2-omni.html` | 36611 | READY |
| 275 | Xiaomi | MiMo V2 Pro | 3:13 | `xiaomi/mimo-v2-pro.html` | 32130 | READY |
| 276 | Xiaomi | MiMo V2.5 Flash | 3:24 | `xiaomi/mimo-v2-5-flash.html` | 22175 | READY |
| 277 | Xiaomi | MiMo V2.5 Pro | 4:59 | `xiaomi/mimo-v2-5-pro.html` | 26219 | READY |
| 278 | Xiaomi | MiMo V2.6 Flash | 227:40 | `xiaomi/mimo-v2-6-flash.html` | 179604 | READY |
| 279 | Xiaomi | MiMo V2.6 Pro | пусто | `xiaomi/mimo-v2-6-pro.html` | 0 | PLACEHOLDER |
| 280 | Z.ai | GLM 4.5 Air Thinking | 1:28 | `z-ai/glm-4-5-air-thinking.html` | 26093 | READY |
| 281 | Z.ai | GLM 4.5 Thinking | 1:40 | `z-ai/glm-4-5-thinking.html` | 28913 | READY |
| 282 | Z.ai | GLM 4.6 Thinking | 4:35 | `z-ai/glm-4-6-thinking.html` | 38595 | READY |
| 283 | Z.ai | GLM 4.6V Thinking | 1:50 | `z-ai/glm-4-6v-thinking.html` | 26355 | READY |
| 284 | Z.ai | GLM 4.7 Flash | 1:21 | `z-ai/glm-4-7-flash.html` | 21828 | READY |
| 285 | Z.ai | GLM 4.7 | 2:27 | `z-ai/glm-4-7.html` | 35817 | READY |
| 286 | Z.ai | GLM 4.7 Thinking | 2:51 | `z-ai/glm-4-7-thinking.html` | 29023 | READY |
| 287 | Z.ai | GLM 5 | 2:57 | `z-ai/glm-5.html` | 42193 | READY |
| 288 | Z.ai | GLM 5 Thinking | 6:35 | `z-ai/glm-5-thinking.html` | 34580 | READY |
| 289 | Z.ai | GLM 5.1 | 1:48 | `z-ai/glm-5-1.html` | 35978 | READY |
| 290 | Z.ai | GLM 5.1 Thinking | 17:20 | `z-ai/glm-5-1-thinking.html` | 37950 | READY |
| 291 | Z.ai | GLM 5.3 Flash | 108:00 | `z-ai/glm-5-3-flash.html` | 116684 | READY |
| 292 | Z.ai | GLM 5.3 | 27:49 | `z-ai/glm-5-3.html` | 94094 | READY |
| 293 | Z.ai | GLM 5.4 | пусто | `z-ai/glm-5-4.html` | 0 | PLACEHOLDER |
