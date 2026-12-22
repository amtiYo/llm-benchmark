#!/bin/zsh
# Нейтральный прогон модели: пустая папка вне репо, чистый профиль агента,
# без личных CLAUDE.md / AGENTS.md, skills, MCP, плагинов и памяти.
#
#   tools/neutral-run.sh login <agent>
#       один раз войти в чистый профиль агента (codex, grok-build, vibe, agy; opencode — если нужен платный провайдер)
#   Claude Code: токен подписки из `claude setup-token` положить в $BENCH_PROFILES/claude/oauth-token (chmod 600)
#   Grok Build (бывший Cursor, CLI cursor-agent): login входит по подписке через браузер и кладёт токен
#   из связки ключей в $BENCH_PROFILES/grok-build/auth-token; токен живёт ~60 дней, потом войти снова
#   Mistral Vibe (CLI vibe, `uv tool install mistral-vibe`): login берёт ключ подписки Vibe, который
#   Vibe сам положил в связку при входе через Le Chat, в $BENCH_PROFILES/vibe/api-key
#   Antigravity (CLI agy): login — обычный `agy login` с настоящим HOME. Файла с токеном нет: на старте
#   прогона вход копируется из login-связки в связку прогона, в конце удаляется оттуда
#
#   tools/neutral-run.sh <agent> <model> <effort> <vendor/slug> [prompt-id]
#       agent:  opencode | claude | codex | grok-build | vibe | agy
#       model:  как его понимает агент (opencode/muse-ember-1.1-free, claude-opus-5-5, gpt-6.1-sol, grok-4.7)
#       effort: уровень из каталога модели; без суффикса в названии строки = максимальный;
#               "-" для opencode, если у модели нет уровней (только вкл/выкл рассуждений);
#               grok-build: суффикс id из `cursor-agent models` (grok-4.7 xhigh -> grok-4.7-xhigh),
#               "-" если у модели уровней нет (composer-2.5)
#               vibe: id из каталога Vibe и --thinking (mistral-large-4-0 high), "-" без рассуждений
#               agy: суффикс id из `agy models` (gemini-helium xhigh -> gemini-helium-xhigh)
#       vendor/slug: куда положить результат, относительно «Результаты моделей» (meta/muse-ember-1-1)
#       prompt-id: файл в tools/prompts, по умолчанию A-P3
#
# Промпты B-* (игра на Unreal) получают набор для разработки, одинаковый для claude, codex, grok-build, vibe и agy:
#   - Unreal MCP через tools/unreal-mcp-bridge.py (редактор агент открывает сам, мост ждёт его);
#   - Blender MCP (blender.org lab), в том числе инструменты *_for_cli без открытого Blender;
#   - навыки и хук Epic из tools/agent-kit/unreal-engine-skills
#     (claude: --plugin-dir; codex: ~/.agents/skills + hooks.json;
#      grok-build: --plugin-dir для навыков, хук через agent-kit/grok-build-session-hook.sh;
#      vibe: skill_paths, хука нет — он срабатывает только при уже существующем .uproject;
#      agy: ~/.agents/skills и ~/.gemini/config/mcp_config.json, хука нет по той же причине);
#   - веб-поиск у codex (--search; у claude, grok-build, vibe и agy он встроен).
#   grok-build: плагины аккаунта (GitHub, Gmail, Drive, Calendar, X) в прогон не попадают —
#   их кэш в HOME прогона пустой и только для чтения. Связка ключей у прогона своя, пустая.
#   vibe: коннекторы и плагины аккаунта Le Chat выключены, свой VIBE_HOME; вопросы пользователю
#   (ask_user_question) выключены, как в claude -p. Токены и стоимость — в <папка>/vibe-export.
#   agy: свой ~/.gemini, без GEMINI.md, навыков, хуков, плагинов и MCP из настоящего; встроенные
#   навыки и плагин swarm остаются. В конце печатаются модели всех ответов, с субагентами. Платные AI credits после квоты выключены.
#   Результат B-* — папка проекта: целиком остаётся в $BENCH_RUNS, а исходники без кэшей
#   и без .app копируются в «Результаты моделей/<vendor/slug>/<prompt-id>/» (store_project).
#   opencode для B-* не поддерживается.
#
#   tools/neutral-run.sh pause <папка прогона B-*>
#       остановить идущий прогон: раннер, агента и всё, что он запустил; отработанное время
#       сохраняется в <папка>/run.meta, после этого терминал можно закрыть
#   tools/neutral-run.sh resume <папка прогона B-*>
#       продолжить ту же сессию тем же сообщением, что после лимита; время складывается с прошлым.
#       Субагенты claude не теряются: их записи лежат в папке прогона, при продолжении агент
#       получает уведомление о незаконченных и будит их через SendMessage
#   tools/neutral-run.sh wrapup <папка прогона B-*>
#       сказать агенту, что время вышло: пауза, если прогон идёт, и продолжение сессии
#       текстом из prompts/B-wrapup.txt вместо обычного. Агент доводит игру до рабочего вида
#       и заканчивает сам. Только для codex (режим persistent без потолка времени) и только
#       вручную: другие агенты неверно поймут «время вышло»
#
#   BENCH_FINISH_MIN=450 tools/neutral-run.sh claude … B-P2
#       через 450 минут чистой работы раннер сам останавливает агента и сразу продолжает ту же
#       сессию текстом из prompts/B-finish.txt: пора заканчивать, но доделать можно спокойно.
#       Жёсткой остановки после этого нет. Ожидание лимитов и пауза в счёт не идут.
#       Текст рассчитан на 450 минут. Агент срок видеть не должен (Opus 5.6 2026-12-22 нашёл его
#       в run.meta через полминуты), поэтому порог лежит в ~/bench-runs/.finish/<прогон>, закрытой
#       песочницей. Переменную видно в ps, поэтому для настоящих прогонов лучше заранее положить
#       план в ~/bench-runs/.finish/<vendor-slug>-<prompt-id>: минуты и имя текста, например
#       «450 B-wrapup» (B-wrapup, «время вышло», только для codex; без имени — B-finish)
#
# Переменные окружения:
#   BENCH_PROFILES  где лежат доступы агентов (по умолчанию ~/.bench-profiles); сам HOME
#                   на каждый прогон новый, из профиля берутся только ссылки на ключи,
#                   чтобы кэши (npm, puppeteer, браузеры) не переходили от модели к модели
#   BENCH_PROXY     http-прокси только для процесса агента (например, для гео-ограничений)
#   BENCH_RUNS      где оставлять папки прогонов B-* (по умолчанию ~/bench-runs)
#   BENCH_BLENDER_MCP  папка сервера Blender MCP (по умолчанию ~/Dev/vendor/blender_mcp/mcp)
#   BENCH_RETRY_MIN    B-*: сколько минут ждать после лимита или обрыва перед продолжением сессии (15)
#   BENCH_FINISH_MIN   B-*: через сколько минут работы сказать агенту, что пора заканчивать (не задано: никогда)
#   BENCH_MAX_RESUMES  B-*: сколько раз продолжать сессию, прежде чем сдаться (200)
#   BENCH_CATALOG_CLONE  opencode: дописать в каталог модель, которой там ещё нет, копией похожей
#                        "provider/new-id=existing-id", например
#                        "openrouter/meta/muse-ember-1.1:free=meta/muse-ember"

set -u
zmodload zsh/datetime
zmodload zsh/system   # sysparams[pid] в стороже
SCRIPT_DIR=${0:A:h}
REPO=${SCRIPT_DIR:h}
PROFILES=${BENCH_PROFILES:-$HOME/.bench-profiles}
KIT_DIR=$SCRIPT_DIR/agent-kit/unreal-engine-skills
BRIDGE=$SCRIPT_DIR/unreal-mcp-bridge.py
BLENDER_MCP=${BENCH_BLENDER_MCP:-$HOME/Dev/vendor/blender_mcp/mcp}
BLENDER_BIN=/Applications/Blender.app/Contents/MacOS/Blender
UE_EDITOR="/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app"
UV_BIN=$HOME/.local/bin/uv
KIT=0
FINISH_DIR=$HOME/bench-runs/.finish   # сроки прогонов: внутри закрытой песочницей папки

die() { print -u2 -- "neutral-run: $*"; exit 1; }

# Окружение агента: только PATH, язык и подменённый HOME.
agent_env() {
  local home=$1
  local -a e=(PATH=/opt/homebrew/bin:$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin
              TERM=xterm-256color LANG=en_US.UTF-8
              HOME=$home
              XDG_CONFIG_HOME=$home/.config XDG_DATA_HOME=$home/.local/share
              XDG_CACHE_HOME=$home/.cache XDG_STATE_HOME=$home/.local/state
              TMPDIR=$home/tmp)
  [[ -n ${BENCH_PROXY:-} ]] && e+=(HTTPS_PROXY=$BENCH_PROXY HTTP_PROXY=$BENCH_PROXY
                                    https_proxy=$BENCH_PROXY http_proxy=$BENCH_PROXY)
  print -l -- $e
}

# Набор для B-*: конфиги MCP, навыки и хук в свежем HOME прогона.
setup_kit() {
  local runhome=$1 home=$1/home
  python3 -I - $runhome/mcp.json "$BRIDGE" "$UV_BIN" "$BLENDER_MCP" "$BLENDER_BIN" <<'PY' || die "не записался mcp.json"
import json, sys
out, bridge, uv, bmcp, bbin = sys.argv[1:]
json.dump({"mcpServers": {
    "unreal-mcp": {"type": "stdio", "command": "/usr/bin/python3", "args": [bridge]},
    "blender": {"type": "stdio", "command": uv, "args": ["run", "--project", bmcp, "blender-mcp"],
                "env": {"BLENDER_PATH": bbin}},
}}, open(out, "w"), indent=2)
PY
  # codex: те же серверы в config.toml, навыки в ~/.agents/skills, хук Epic в hooks.json
  cat > $home/.codex/config.toml <<TOML
[mcp_servers.unreal-mcp]
command = "/usr/bin/python3"
args = ["$BRIDGE"]

[mcp_servers.blender]
command = "$UV_BIN"
args = ["run", "--project", "$BLENDER_MCP", "blender-mcp"]
startup_timeout_sec = 60

[mcp_servers.blender.env]
BLENDER_PATH = "$BLENDER_BIN"
TOML
  mkdir -p $home/.agents/skills
  cp -R $KIT_DIR/skills/. $home/.agents/skills/
  cat > $home/.codex/hooks.json <<JSON
{"hooks": {"SessionStart": [{"matcher": "startup|resume|clear",
  "hooks": [{"type": "command", "command": "bash '$KIT_DIR/hooks/unreal-context.sh'", "timeout": 5}]}]}}
JSON
  # grok-build: те же серверы в ~/.cursor/mcp.json, хук Epic через обёртку под формат Cursor
  cp $runhome/mcp.json $home/.cursor/mcp.json
  cat > $home/.cursor/hooks.json <<JSON
{"version": 1, "hooks": {"sessionStart": [{"command": "bash '$SCRIPT_DIR/agent-kit/grok-build-session-hook.sh' '$KIT_DIR/hooks/unreal-context.sh'"}]}}
JSON
  # agy: навыки он сам берёт из ~/.agents/skills, серверы — из своего mcp_config.json
  mkdir -p $home/.gemini/config
  cp $runhome/mcp.json $home/.gemini/config/mcp_config.json
  # vibe: навыки он сам берёт из ~/.agents/skills, но отвергает описание длиннее 1024 символов
  # (create-toolset, unreal-skill) — в копии прогона описание обрезается, текст навыка тот же.
  # Те же серверы дописываются после ключей верхнего уровня.
  if [[ -f $home/.vibe/config.toml ]]; then
    python3 -I - $home/.agents/skills <<'PY' || die "не обрезались описания навыков для vibe"
import pathlib, re, sys
for p in pathlib.Path(sys.argv[1]).glob('*/SKILL.md'):
    s = p.read_text()
    m = re.match(r'(---\n.*?^description:\s*)(.+?)(\n[a-z_-]+:|\n---)', s, re.S | re.M)
    if not m:
        continue
    d = m.group(2).strip()
    q = d[:1] if d[:1] in '"\'' else ''
    body = d[1:-1] if q and d.endswith(q) else d
    if len(body) > 1024:
        body = body[:1020].rstrip() + '...'
        s = s[:m.start(2)] + (q + body + q if q else body) + s[m.end(2):]
        p.write_text(s)
PY
    cat >> $home/.vibe/config.toml <<TOML

[[mcp_servers]]
name = "unreal-mcp"
transport = "stdio"
command = "/usr/bin/python3"
args = ["$BRIDGE"]

[[mcp_servers]]
name = "blender"
transport = "stdio"
command = "$UV_BIN"
args = ["run", "--project", "$BLENDER_MCP", "blender-mcp"]
startup_timeout_sec = 60
env = { BLENDER_PATH = "$BLENDER_BIN" }
TOML
  fi
}

# vibe: свой VIBE_HOME без плагинов аккаунта Le Chat, всё одобряется без вопросов.
# Веб-поиск у Vibe — встроенный коннектор аккаунта рядом с Gmail, GitHub, Drive и прочими:
# коннекторы включены, но каждый, кроме web_search, выключен по имени: список из кэша
# настоящего ~/.vibe плюс известные на 2026-12-16. Новый коннектор аккаунта сюда не попадёт —
# после старта проверить в логе, что инструментов gmail., github_app. и т.п. нет.
VIBE_CONNECTORS=(atlassian notion box stripe linear slack github_app outlook_calendar gmail outlook
  google_calendar sharepoint_mcp bigquery google_drive_mcp teams)
setup_vibe() {
  local home=$1 c
  mkdir -p $home/.vibe
  [[ -f $home/.vibe/config.toml ]] && return
  local -a names=($VIBE_CONNECTORS ${(f)"$(python3 -I - <<'PY' 2>/dev/null
import json, os
d = json.load(open(os.path.expanduser('~/.vibe/connector_bootstrap_cache.json')))
for v in d.values():
    for c in v.get('payload', {}).get('connectors', []):
        print(c['name'])
PY
)"})
  names=(${(u)names:#web_search})
  cat > $home/.vibe/config.toml <<'TOML'
enable_connectors = true
experimental_enable_remote_plugins = false
experimental_enable_registry_skills = false
enable_update_checks = false
enable_notifications = false
enable_telemetry = false
enable_pr_monitoring = false
bypass_tool_permissions = true
default_approval_policy = "auto-approve"
disabled_tools = ["ask_user_question"]
TOML
  for c in $names; do printf '\n[[connectors]]\nname = "%s"\ndisabled = true\n' $c; done >> $home/.vibe/config.toml
}

# Своя незапертая связка ключей прогона (grok-build, agy): агенты ходят в связку сами, а в подменённом
# HOME macOS не находит login-связку и предлагает её «сбросить».
setup_keychain() {
  local home=$1 kc=$1/Library/Keychains/bench.keychain-db
  mkdir -p $home/Library/Keychains $home/Library/Preferences
  [[ -e $kc ]] && return
  local -a x=(env -i PATH=/usr/bin:/bin HOME=$home)
  $x security create-keychain -p '' $kc && $x security set-keychain-settings $kc &&
    $x security list-keychains -d user -s $kc && $x security default-keychain -d user -s $kc ||
    die "не создалась связка ключей прогона $kc"
}

# agy: вход лежит в связке ключей (запись gemini/antigravity). Копируется в связку прогона через
# stdin, чтобы токен не попал ни в файл, ни в список процессов. Настройки: всё одобряется без вопросов.
setup_agy() {
  local home=$1 kc=$1/Library/Keychains/bench.keychain-db cred
  setup_keychain $home
  cred=$(security find-generic-password -s gemini -a antigravity -w 2>/dev/null) && [[ -n $cred ]] ||
    die "нет входа agy в связке ключей: tools/neutral-run.sh login agy"
  env -i PATH=/usr/bin:/bin HOME=$home security unlock-keychain -p '' $kc
  print -r -- "add-generic-password -U -s gemini -a antigravity -w \"$cred\" \"$kc\"" |
    env -i PATH=/usr/bin:/bin HOME=$home security -i >/dev/null 2>&1
  [[ $(env -i PATH=/usr/bin:/bin HOME=$home security find-generic-password -s gemini -a antigravity -w $kc 2>/dev/null) == $cred ]] ||
    die "вход agy не скопировался в связку прогона"
  mkdir -p $home/.gemini/antigravity-cli $home/.gemini/config
  [[ -f $home/.gemini/antigravity-cli/settings.json ]] || print -r -- '{"toolPermission": "always-proceed",
  "artifactReviewPolicy": "always-proceed", "allowNonWorkspaceAccess": true, "enableTerminalSandbox": false,
  "useG1Credits": false, "showFeedbackSurvey": false}' > $home/.gemini/antigravity-cli/settings.json
}
drop_agy_login() {
  env -i PATH=/usr/bin:/bin HOME=$1 security delete-generic-password -s gemini -a antigravity \
    $1/Library/Keychains/bench.keychain-db >/dev/null 2>&1
}

# grok-build: свой HOME прогона без доступа к личным настройкам. Связка ключей нужна под метку входа.
# Плагины аккаунта Cursor (GitHub, Gmail, Drive, Calendar, X) скачиваются в plugins/cache:
# каталог пустой и только для чтения, их навыки и MCP в прогон не попадают.
setup_grok_build() {
  local home=$1
  mkdir -p $home/.cursor/plugins/cache
  chmod 555 $home/.cursor/plugins/cache
  setup_keychain $home
  # субагенты на модели прогона, веб-поиск без подтверждения, без песочницы (как у codex и claude)
  [[ -f $home/.cursor/cli-config.json ]] || print -r -- '{"version": 1, "exploreSubagentModel": "inherit",
  "autoAcceptWebSearch": true, "sandbox": {"mode": "disabled"},
  "permissions": {"allow": [], "deny": []}, "approvalMode": "allowlist"}' > $home/.cursor/cli-config.json
}

# grok-build: токен подписки из профиля; за сутки до конца срока — отказ, долгий прогон не доживёт
grok_token() {
  local tok=$PROFILES/grok-build/auth-token
  [[ -s $tok ]] || die "нет токена $tok: tools/neutral-run.sh login grok-build"
  python3 -I - $tok <<'PY' || die "токен Grok Build истекает: tools/neutral-run.sh login grok-build"
import base64, json, sys, time
p = open(sys.argv[1]).read().strip().split('.')[1]
sys.exit(0 if json.loads(base64.urlsafe_b64decode(p + '=='))['exp'] - time.time() > 86400 else 1)
PY
  print -r -- $(<$tok)
}

agent_cmd() {   # agent model effort runhome; промпт добавляется последним аргументом снаружи
  local agent=$1 model=$2 effort=$3 runhome=$4
  local -a kit_claude=() kit_codex_top=() kit_codex=() kit_grok=(--output-format text)
  if (( KIT )); then
    kit_claude=(--strict-mcp-config --mcp-config $runhome/mcp.json --plugin-dir $KIT_DIR)
    kit_codex_top=(--search)
    kit_codex=(--dangerously-bypass-hook-trust)
    # stream-json: в логе id сессии для продолжения, вызовы инструментов и токены
    kit_grok=(--approve-mcps --plugin-dir $KIT_DIR --output-format stream-json)
  fi
  case $agent in
    opencode)
      # свежий каталог моделей: в чистом профиле встроенный устаревает
      curl -fsS https://models.dev/api.json -o $runhome/models.json || die "не скачался каталог models.dev"
      if [[ -n ${BENCH_CATALOG_CLONE:-} ]]; then
        python3 -I - $runhome/models.json "$BENCH_CATALOG_CLONE" <<'PY' >&2 || die "BENCH_CATALOG_CLONE не применился"
import json, sys
path, spec = sys.argv[1], sys.argv[2]
new, src = spec.split('=', 1)
prov, new_id = new.split('/', 1)
d = json.load(open(path)); models = d[prov]['models']
m = dict(models[src]); m['id'] = new_id; m['name'] = new_id
if new_id.endswith(':free'):
    m['cost'] = {'input': 0, 'output': 0}
models[new_id] = m
json.dump(d, open(path, 'w'))
print(f'catalog: {prov}/{new_id} <- {src}')
PY
      fi
      print -l -- OPENCODE_MODELS_PATH=$runhome/models.json OPENCODE_DISABLE_CLAUDE_CODE=1 \
        OPENCODE_DISABLE_AUTOUPDATE=1 -- \
        opencode run --standalone --auto -m "$([[ $effort == - ]] && print -r -- $model || print -r -- "$model#$effort")" ;;
    claude)
      local tok=$PROFILES/claude/oauth-token
      [[ -s $tok ]] || die "нет токена $tok (claude setup-token)"
      # субагенты на модели прогона: встроенный Explore иначе идёт на Haiku, а промпт обещает ту же модель
      # своя временная папка: общую /tmp/claude-<uid> закрывает песочница, без неё claude не стартует
      print -l -- CLAUDE_CONFIG_DIR=$runhome/home/.claude CLAUDE_CODE_DISABLE_AUTO_MEMORY=1 \
        CLAUDE_CODE_TMPDIR=$runhome/home/tmp \
        CLAUDE_CODE_SUBAGENT_MODEL=$model CLAUDE_CODE_OAUTH_TOKEN=$(<$tok) -- \
        claude -p --dangerously-skip-permissions --model "$model" --effort "$effort" $kit_claude \
          ${SID:+${${RESUME:#1}:+--session-id}} ${SID:+${${(M)RESUME:#1}:+--resume}} $SID ;;
    codex)
      # продолжение: codex exec resume <id> <промпт>, флаги те же
      print -l -- CODEX_HOME=$runhome/home/.codex -- \
        codex $kit_codex_top exec ${${(M)RESUME:#1}:+resume} --skip-git-repo-check \
          --dangerously-bypass-approvals-and-sandbox $kit_codex \
          --disable memories --disable apps \
          -m "$model" -c "model_reasoning_effort=\"$effort\"" ${${(M)RESUME:#1}:+$SID} ;;
    grok-build)
      local tok; tok=$(grok_token) || exit 1
      print -l -- CURSOR_DATA_DIR=$runhome/home/.cursor CURSOR_AUTH_TOKEN=$tok -- \
        cursor-agent -p --trust --force $kit_grok \
          --model "$([[ $effort == - ]] && print -r -- $model || print -r -- "$model-$effort")" \
          ${${(M)RESUME:#1}:+--resume} ${${(M)RESUME:#1}:+$SID} ;;
    vibe)
      local key=$PROFILES/vibe/api-key
      [[ -s $key ]] || die "нет ключа $key: tools/neutral-run.sh login vibe"
      # -p последним: промпт добавляется после него. --model и --thinking только для новой
      # сессии: при --resume vibe их отвергает, модель и уровень берутся из сессии
      local -a mt=()
      [[ $RESUME == 1 ]] || mt=(--model $model ${${effort:#-}:+--thinking} ${effort:#-})
      print -l -- VIBE_HOME=$runhome/home/.vibe MISTRAL_API_KEY=$(<$key) -- \
        vibe --auto-approve --trust $mt \
          --output ${${KIT:#0}:+streaming}${${KIT:#1}:+text} --output-dir $runhome/vibe-export \
          ${SID:+${${RESUME:#1}:+--session-id}} ${SID:+${${(M)RESUME:#1}:+--resume}} $SID -p ;;
    agy)
      # --no-server: без общего фонового сервера, он пережил бы прогон; -p последним, за ним промпт
      print -l -- -- agy --no-server --dangerously-skip-permissions \
        --model "$([[ $effort == - ]] && print -r -- $model || print -r -- "$model-$effort")" \
        --output-format ${${KIT:#0}:+stream-json}${${KIT:#1}:+text} \
        ${${(M)RESUME:#1}:+--conversation} ${${(M)RESUME:#1}:+$SID} -p ;;
    *) die "неизвестный агент: $agent" ;;
  esac
}

if [[ ${1:-} == login ]]; then
  agent=${2:-}; home=$PROFILES/$agent
  mkdir -p $home/.claude $home/.codex
  local -a env=("${(@f)$(agent_env $home)}")
  case $agent in
    claude)   die "для claude: claude setup-token, токен в $home/oauth-token" ;;
    codex)    exec env -i $env CODEX_HOME=$home/.codex codex login ;;
    opencode) exec env -i $env opencode auth login ;;
    grok-build)
      # Вход с настоящим HOME: токен ложится в login-связку. В подменённом HOME macOS не находит
      # связку и предлагает её сбросить — нажимать «Отмена». Дальше токен берётся в файл,
      # macOS спросит доступ security к записи cursor-access-token — «Разрешить».
      CURSOR_DATA_DIR=$home/.cursor cursor-agent login || die "вход не удался"
      ( umask 077; security find-generic-password -s cursor-access-token -a cursor-user -w > $home/auth-token ) ||
        die "не прочитался токен из связки ключей"
      print -- "токен: $home/auth-token"; exit 0 ;;
    vibe)
      # ключ подписки Vibe: его кладёт в связку сам vibe при входе через Le Chat (`vibe --setup`
      # с настоящим HOME); macOS спросит доступ security к записи ai.mistral.vibe — «Разрешить»
      mkdir -p $home
      ( umask 077; security find-generic-password -s ai.mistral.vibe -a MISTRAL_API_KEY -w > $home/api-key ) ||
        die "нет ключа в связке: сначала войти в vibe с настоящим HOME (vibe --setup)"
      print -- "ключ: $home/api-key"; exit 0 ;;
    agy) exec agy login ;;   # с настоящим HOME: вход ложится в login-связку, откуда его берёт setup_agy
    *) die "login: укажи claude, codex, grok-build, vibe, agy или opencode" ;;
  esac
fi

# B-*: состояние прогона в его папке. run.meta: параметры и отработанное время (переживает паузу),
# run.state: живой раннер, начало текущего отрезка и ожидание лимитов в нём
read_kv() {   # файл префикс: строки key=value -> переменные <префикс>_key
  local k v
  while IFS='=' read -r k v; do [[ $k =~ '^[a-z_]+$' ]] && typeset -g "$2_$k=$v"; done < $1
}
descendants() { local p; for p in $(pgrep -P $1); do print -- $p; descendants $p; done }
# всё, что запустил агент: редактор и игру он часто пускает в фоне, они уходят от родителя,
# поэтому ищем ещё и по пути проекта
run_procs() {   # папка прогона, корневой процесс
  descendants $2
  pgrep -f -- "$1/"
  lsof -a -c Blender -d cwd -Fpn 2>/dev/null | awk -v r="$1/" '/^p/{p=substr($0,2)} /^n/{if(index(substr($0,2),r)==1) print p}'
}

if [[ ${1:-} == pause ]]; then
  run=${${2:?"pause: укажи папку прогона"}:A}
  [[ -f $run/run.meta && -f $run/run.state ]] || die "pause: $run сейчас не идёт (нет run.state)"
  read_kv $run/run.meta m; read_kv $run/run.state s
  now=$EPOCHSECONDS waited=${s_waited:-0}
  [[ -n ${s_wait_start:-} ]] && waited=$(( waited + now - s_wait_start ))
  procs=($(run_procs $run $s_runner))
  procs=(${(u)procs:#$$})
  kill -KILL $s_runner 2>/dev/null
  (( ${#procs} )) && { kill -TERM $procs 2>/dev/null; sleep 5; kill -KILL $procs 2>/dev/null }
  elapsed=$(( m_elapsed + now - s_seg_start - waited ))
  sed -i '' "s/^elapsed=.*/elapsed=$elapsed/" $run/run.meta
  rm -f $run/run.state
  [[ $m_agent == agy ]] && drop_agy_login $run/home   # раннер убит через KILL, его trap не сработал
  printf 'pause:   %s\n         отработано %d:%02d, процессов остановлено %d\n         продолжить: %s resume %s\n' \
    $run $(( elapsed / 3600 )) $(( elapsed % 3600 / 60 )) $(( ${#procs} + 1 )) $0 $run
  exit 0
fi

if [[ ${1:-} == wrapup ]]; then
  run=${${2:?"wrapup: укажи папку прогона"}:A}
  [[ -f $run/run.meta ]] || die "wrapup: нет $run/run.meta"
  grep -qx 'agent=codex' $run/run.meta || die "wrapup только для codex: другие агенты неверно поймут «время вышло»"
  [[ -f $run/run.state ]] && { $0 pause $run || exit 1 }
  # убитый редактор отпускает порт 8000 не сразу, а resume без свободного порта не стартует
  for i in {1..30}; do lsof -nP -iTCP:8000 -sTCP:LISTEN >/dev/null 2>&1 || break; sleep 2; done
  exec $0 resume $run "$(<$SCRIPT_DIR/prompts/B-wrapup.txt)"
fi

RESUME_RUN=0 RESUME_MSG=
if [[ ${1:-} == resume ]]; then
  RESUME_MSG=${3:-}
  run=${${2:?"resume: укажи папку прогона"}:A}
  [[ -f $run/run.meta ]] || die "resume: нет $run/run.meta"
  if [[ -f $run/run.state ]]; then
    read_kv $run/run.state s
    kill -0 $s_runner 2>/dev/null && die "resume: прогон ещё идёт (раннер $s_runner)"
  fi
  read_kv $run/run.meta m
  set -- $m_agent $m_model $m_effort $m_dest $m_pid
  RESUME_RUN=1
fi

(( $# >= 4 )) || { sed -n '2,18p' $0; exit 1; }
agent=$1 model=$2 effort=$3 dest=$4 pid=${5:-A-P3}
prompt_file=$SCRIPT_DIR/prompts/$pid.txt
[[ -f $prompt_file ]] || die "нет промпта $prompt_file"
prompt=$(<$prompt_file)
target="$REPO/Результаты моделей/$dest.html"
[[ $pid == B-* ]] && KIT=1

if (( KIT )); then
  [[ $agent == opencode ]] && die "B-* гоняем только через claude, codex, grok-build, vibe или agy"
  [[ -d $UE_EDITOR ]] || die "нет Unreal 5.9: $UE_EDITOR"
  [[ -x $BLENDER_BIN ]] || die "нет Blender: $BLENDER_BIN"
  [[ -d $BLENDER_MCP ]] || die "нет Blender MCP: $BLENDER_MCP"
  # мост ходит на порт 8000: редактор от прошлого прогона перехватил бы вызовы
  lsof -nP -iTCP:8000 -sTCP:LISTEN >/dev/null 2>&1 && die "порт 8000 занят: закрой Unreal Editor от прошлого прогона"
  if (( RESUME_RUN )); then
    [[ -d $run/game ]] || die "resume: нет $run/game"
  else
    # долгий прогон держим не в TMPDIR: его чистит перезагрузка
    run=${BENCH_RUNS:-$HOME/bench-runs}/${dest//\//-}-$pid-$(date +%Y%m%d-%H%M%S)
    mkdir -p $run || die "не создать $run"
  fi
else
  (( RESUME_RUN )) && die "resume есть только у прогонов B-*"
  [[ -d ${target:h} ]] || die "нет папки вендора ${target:h}"
  run=$(mktemp -d)          # случайная папка в системном TMPDIR
fi
work=$run/game home=$run/home
mkdir -p $work $home/.claude $home/.codex $home/.cursor $home/.local/share/opencode $home/tmp
[[ $agent == grok-build ]] && { grok_token > /dev/null || exit 1; setup_grok_build $home }
[[ $agent == vibe ]] && setup_vibe $home
[[ $agent == agy ]] && { setup_agy $home; trap 'drop_agy_login $home' EXIT; trap 'drop_agy_login $home; exit 130' INT TERM HUP }
# vibe ищет проектный .vibe/config.toml от папки игры вверх до корня; пустой файл в папке
# прогона обрывает поиск раньше закрытых песочницей ~/bench-runs и ~/.vibe
[[ $agent == vibe ]] && { mkdir -p $run/.vibe; [[ -f $run/.vibe/config.toml ]] || : > $run/.vibe/config.toml }
# в свежий HOME — только ссылки на доступы из профиля
link_cred() { [[ -e $1 && ! -L $2 ]] && ln -s $1 $2 }
link_cred $PROFILES/opencode/.local/share/opencode/auth.json $home/.local/share/opencode/auth.json
link_cred $PROFILES/codex/.codex/auth.json $home/.codex/auth.json
(( KIT && ! RESUME_RUN )) && setup_kit $run
# модели иногда пишут мимо папки прогона в /tmp: запомнить, что там было до старта
tmp_before=(/private/tmp/*(N))

local -a env=("${(@f)$(agent_env $home)}")
# B-*: у claude сессия с заранее известным id, чтобы её можно было продолжить;
# у codex, grok-build и agy id берётся из лога первого запуска
grok_sid() { grep -m1 -oE '"type":"system","subtype":"init".*"session_id":"[0-9a-f-]+"' $run/agent.log | grep -oE '[0-9a-f-]{36}' | tail -1 }
agy_sid() { grep -m1 -E '"event": ?"init"' $run/agent.log | grep -oE '"conversation_id": ?"[0-9a-f-]+"' | grep -oE '[0-9a-f-]{36}' }
SID= RESUME=0 prev=0
if (( RESUME_RUN )); then
  SID=$m_sid prev=$m_elapsed
  [[ $agent == codex ]] && SID=$(grep -m1 -oE '^session id: [0-9a-f-]+' $run/agent.log | cut -d' ' -f3)
  [[ $agent == grok-build ]] && SID=$(grok_sid)
  [[ $agent == agy ]] && SID=$(agy_sid)
else
  (( KIT )) && [[ $agent == claude || $agent == vibe ]] && SID=$(uuidgen | tr A-Z a-z)
  (( KIT )) && print -l -- agent=$agent model=$model effort=$effort dest=$dest pid=$pid sid=$SID elapsed=0 > $run/run.meta
  if (( KIT )); then
    plan=$FINISH_DIR/${dest//\//-}-$pid
    if [[ -n ${BENCH_FINISH_MIN:-} ]]; then
      mkdir -p $FINISH_DIR; print -- "$BENCH_FINISH_MIN B-finish" > $FINISH_DIR/${run:t}
    elif [[ -f $plan ]]; then
      mv $plan $FINISH_DIR/${run:t}   # план одноразовый: следующий прогон этой модели его не получит
    fi
  fi
  # cursor-agent обновляется сам: версия на старте, чтобы было видно, если поменялась посреди прогона
  (( KIT )) && [[ $agent == grok-build ]] && print -- "cli=$(cursor-agent --version 2>/dev/null)" >> $run/run.meta
  (( KIT )) && [[ $agent == vibe ]] && print -- "cli=$(vibe --version 2>/dev/null)" >> $run/run.meta
  (( KIT )) && [[ $agent == agy ]] && print -- "cli=$(agy --version 2>/dev/null)" >> $run/run.meta
fi

# Песочница (sandbox-exec) для агента и всего, что он запускает: подменённый HOME не мешает
# ходить по абсолютным путям, и 2026-12-16 Mistral через 3 минуты полез в ~/bench-runs.
# Закрыты чужие прогоны и архивы, репо с результатами, доступы других агентов, сессии и память
# агентов на этом Mac (там обсуждаются другие прогоны) и личные папки. Открыты папка прогона,
# из tools только мост MCP и agent-kit (в самом раннере и prompts написано про сроки), Blender MCP и доступ своего агента. Unreal, Blender и кэши движка не трогаем.
sandbox_profile() {
  local -a deny=($HOME/bench-runs $HOME/Dev $PROFILES $HOME/.claude $HOME/.codex $HOME/.cursor
    $HOME/.vibe $HOME/.gemini $HOME/.t3 $HOME/.grok $HOME/.local/share/opencode $HOME/.config/opencode
    $HOME/Pictures $HOME/Documents $HOME/Desktop $HOME/Downloads /private/tmp/claude-501)
  # свой профиль на запись: codex обновляет в нём токен (auth.json — ссылка из HOME прогона)
  local -a rw=(${run:A} $PROFILES/$agent) ro=($BRIDGE $SCRIPT_DIR/agent-kit ${BLENDER_MCP:A})
  # auth.json в профиле opencode — ссылка на личный: открыт только этот файл, папка с сессиями закрыта
  [[ $agent == opencode ]] && ro+=(${PROFILES:A}/opencode/.local/share/opencode/auth.json(N:A))
  local p
  print -rn -- "(version 1)(allow default)(deny file-read* file-write*"
  for p in $deny; do print -rn -- " (subpath \"$p\")"; done
  print -rn -- ")(allow file-read* file-write*"
  for p in $rw; do print -rn -- " (subpath \"$p\")"; done
  print -rn -- ")(allow file-read*"
  for p in $ro; do print -rn -- " (subpath \"$p\")"; done
  # realpath делает lstat каждой папки на пути: родителям открытых путей разрешён только
  # stat самой папки (literal), без списка содержимого
  local -aU up=()
  for p in $rw $ro; do
    p=${p:h}
    while [[ $p != / ]]; do up+=($p); p=${p:h}; done
  done
  print -rn -- ")(allow file-read-metadata"
  for p in $up; do print -rn -- " (literal \"$p\")"; done
  print -rn -- ")"
}
SANDBOX=$(sandbox_profile)

# агент целиком: env -- команда промпт; лог дописывается
run_agent() {   # промпт
  local -a spec=("${(@f)$(agent_cmd $agent $model $effort $run)}")
  local i=${spec[(i)--]}
  ( cd $work && env -i $env ${spec[1,i-1]} sandbox-exec -p "$SANDBOX" ${spec[i+1,-1]} "$1" < /dev/null ) 2>&1 | tee -a $run/agent.log
  return ${pipestatus[1]}
}

# B-*: в репо идут исходники проекта, без кэшей Unreal и готового .app (его место в GitHub Release).
# Tools/Art и похожие папки с исходными загрузками не копируем: модели обычно оставляют скрипт,
# который их скачивает, а импортированные ассеты уже лежат в Content.
STORE_EXCLUDES=(Binaries DerivedDataCache Intermediate Saved '*.app' Tools/Art .DS_Store
  Build/Player Build/Mac/FileOpenOrder 'Build/Mac/*.stamp' 'Build/Mac/*.PackageVersionCounter'
  '*.xcworkspace' '*.xcodeproj' node_modules)
store_project() {   # src dst
  local src=$1 dst=$2
  [[ -e $dst ]] && { print -- "store:   $dst уже есть, не перезаписываю"; return 1 }
  mkdir -p $dst || return 1
  rsync -a ${STORE_EXCLUDES/#/--exclude=} $src/ $dst/ || { print -- "store:   rsync упал"; return 1 }
  print -- "store:   $(du -sh $dst | cut -f1) -> $dst"
  local big=(${(f)"$(find $dst -type f -size +50M)"})
  (( ${#big} )) && { print -- "store:   файлы больше 50 МБ (GitHub предупредит, от 100 МБ отклонит):"; print -l -- "  "$^big; }
  return 0
}

# сессия кончилась из-за лимита подписки, а не потому что модель закончила
hit_limit() {
  # узкие шаблоны: в отчёте об игре легко встретить «rate limit» или «limit reached»
  tail -n 30 $run/agent.log | grep -qiE "usage limit|hit your limit|out of credits" && return 0
  # grok-build (stream-json): итоговая запись сессии с ошибкой
  [[ $agent == grok-build ]] && tail -n 5 $run/agent.log | grep -qE '^\{"type":"result".*"is_error":true' && return 0
  # agy (stream-json): итоговая запись со статусом не SUCCESS
  [[ $agent == agy ]] && tail -n 5 $run/agent.log | grep -E '"event": ?"result"' | grep -qvE '"status": ?"SUCCESS"'
}

print -- "run dir: $run"
print -- "agent:   $agent  model: $model  effort: $effort  prompt: $pid"
[[ -n ${BENCH_PROXY:-} ]] && print -- "proxy:   $BENCH_PROXY"

# без слов из hit_limit: агент печатает промпт в лог, иначе раннер примет его за новый лимит
CONTINUE="Your session was interrupted. Continue the task where you left off."
start=$EPOCHSECONDS waited=0 resumes=0
# сторож BENCH_FINISH_MIN: отдельный процесс, время считает по run.state (ожидание лимитов не идёт).
# В срок ставит метку run.finish и останавливает агента; цикл ниже продолжает сессию текстом B-finish
finish_watch() {   # минуты
  local me=$sysparams[pid] now p; local -a procs
  while sleep ${BENCH_FINISH_POLL:-20}; do
    kill -0 $$ 2>/dev/null || return
    [[ -f $run/run.state ]] || continue
    unset s_wait_start; read_kv $run/run.state s; now=$EPOCHSECONDS
    [[ -n ${s_wait_start:-} ]] && continue
    (( prev + now - s_seg_start - s_waited >= $1 * 60 )) || continue
    : > $run/run.finish
    procs=(${(f)"$(run_procs $run $$)"})
    # сам раннер, сторож и его дети остаются
    for p in $$ $me $(descendants $me); do procs=(${procs:#$p}); done
    procs=(${(u)procs:#})
    kill -TERM $procs 2>/dev/null; sleep 5; kill -KILL $procs 2>/dev/null
    return
  done
}
write_state() { (( KIT )) && print -l -- runner=$$ seg_start=$start waited=$waited ${1:+wait_start=$1} > $run/run.state }
write_state
fmin= ftext=B-finish
if (( KIT )) && [[ -f $FINISH_DIR/${run:t} ]]; then
  read -r fmin ftext < $FINISH_DIR/${run:t}
  : ${ftext:=B-finish}
  [[ $fmin == <-> && -f $SCRIPT_DIR/prompts/$ftext.txt ]] || die "непонятный срок в $FINISH_DIR/${run:t}"
  [[ $ftext == B-wrapup && $agent != codex ]] && die "B-wrapup только для codex"
elif (( RESUME_RUN )); then
  fmin=${m_finish_min:-}   # прогоны до 2026-12-22 хранили срок в run.meta
fi
FINISH=$(<$SCRIPT_DIR/prompts/$ftext.txt)
if (( KIT && RESUME_RUN )) && [[ -n ${m_finish_sent:-} ]]; then
  CONTINUE="$CONTINUE $FINISH" fmin=
fi
watcher=
if (( KIT )) && [[ -n $fmin ]]; then
  rm -f $run/run.finish
  finish_watch $fmin & watcher=$!
fi
if (( RESUME_RUN )); then
  printf 'resume:  сессия %s, уже отработано %d:%02d\n' $SID $(( prev / 3600 )) $(( prev % 3600 / 60 ))
  [[ -n $RESUME_MSG ]] && print -- "message: $RESUME_MSG"
  RESUME=1; run_agent "${RESUME_MSG:-$CONTINUE}"; code=$?
else
  run_agent "$prompt"; code=$?
fi

# B-*: при лимите или обрыве ждём и продолжаем ту же сессию, а не начинаем заново.
# Ctrl-C (130) останавливает прогон. Ожидание не входит в время прогона.
retry_min=${BENCH_RETRY_MIN:-15} max_resumes=${BENCH_MAX_RESUMES:-200}
while (( KIT && code != 130 && resumes < max_resumes )) && { [[ -f $run/run.finish ]] || (( code != 0 )) || hit_limit }; do
  [[ $agent == codex ]] && SID=$(grep -m1 -oE '^session id: [0-9a-f-]+' $run/agent.log | cut -d' ' -f3)
  [[ $agent == grok-build ]] && SID=$(grok_sid)
  [[ $agent == agy ]] && SID=$(agy_sid)
  [[ -n $SID ]] || { print -- "neutral-run: не нашёл id сессии, продолжить нечего"; break }
  if [[ -f $run/run.finish ]]; then
    wait $watcher 2>/dev/null; watcher=   # дождаться, пока сторож добьёт процессы
    rm -f $run/run.finish
    now=$(( prev + EPOCHSECONDS - start - waited ))
    print -- finish_sent=$now >> $run/run.meta
    printf 'neutral-run: %s, отработано %d:%02d, прошу агента заканчивать\n' $(date +%H:%M) $(( now / 3600 )) $(( now % 3600 / 60 ))
    # если дальше будет лимит или обрыв, просьба повторится вместе с продолжением
    CONTINUE="$CONTINUE $FINISH" RESUME=1
    run_agent "$FINISH"; code=$?
    continue
  fi
  print -- "neutral-run: агент остановился (exit $code), $(date +%H:%M) жду $retry_min мин и продолжаю сессию $SID"
  t0=$EPOCHSECONDS; write_state $t0
  sleep $(( retry_min * 60 )); waited=$(( waited + EPOCHSECONDS - t0 )); write_state
  resumes=$(( resumes + 1 )) RESUME=1
  run_agent "$CONTINUE"; code=$?
done
[[ -n $watcher ]] && { kill $(descendants $watcher) $watcher 2>/dev/null; rm -f $run/run.finish }
# время прогона: прошлые отрезки (до паузы) плюс этот, без ожидания лимитов
secs=$(( prev + EPOCHSECONDS - start - waited ))
if (( KIT )); then
  sed -i '' "s/^elapsed=.*/elapsed=$secs/" $run/run.meta
  rm -f $run/run.state
fi

printf 'exit: %d\ntime: %d:%02d  (%d s, в Model Board писать %d/86400)\n' \
  $code $(( secs / 60 )) $(( secs % 60 )) $secs $secs
(( resumes )) && printf 'resumes: %d, ожидание лимитов %d мин (в время не входит)\n' $resumes $(( waited / 60 ))

tmp_after=(/private/tmp/*(N)); tmp_new=(${tmp_after:|tmp_before})
(( ${#tmp_new} )) && { print -- "в /tmp появилось за время прогона (проверить и удалить, если это от модели):"; print -l -- "  "$^tmp_new; }

if (( KIT )) && [[ $agent == grok-build ]]; then
  # субагент может уйти на другую модель, если модель сама её назовёт: сравнение было бы нечестным
  sub=(${(f)"$(python3 -I - $run/agent.log <<'PY'
import json, sys
seen = set()
for line in open(sys.argv[1], errors='replace'):
    if '"taskToolCall"' not in line or not line.startswith('{'):
        continue
    try:
        a = json.loads(line)['tool_call']['taskToolCall']['args']
    except (ValueError, KeyError, TypeError):
        continue
    seen.add(a.get('model') or 'inherit')
print('\n'.join(sorted(seen)))
PY
)"})
  sub=(${sub:#})
  (( ${#sub} )) && print -- "субагенты: ${(j:, :)sub} (модель прогона: $model${${effort:#-}:+-$effort})"
fi

if [[ $agent == agy ]]; then
  # субагенту agy можно назначить другую модель (уровни flash_lite, flash, pro): в записях сессий
  # указана модель каждого ответа, чужая делает сравнение нечестным
  python3 -I - $home "$model${${effort:#-}:+-$effort}" <<'PY'
import collections, glob, json, sys
home, want = sys.argv[1:]
n = collections.Counter()
for f in glob.glob(home + '/.gemini/antigravity-cli/brain/*/.system_generated/logs/transcript.jsonl'):
    for line in open(f, errors='replace'):
        try:
            m = json.loads(line).get('model')
        except (ValueError, AttributeError):
            continue
        if m:
            n[m] += 1
print('модели:  ' + (', '.join(f'{m} ({c})' for m, c in n.most_common()) or 'не нашёл в записях сессий'))
if set(n) - {want}:
    print(f'         ВНИМАНИЕ: часть ответов не от {want}')
PY
fi

if (( KIT )); then
  print -- "result:  папка проекта $work"
  pgrep -q UnrealEditor && print -- "         Unreal Editor ещё открыт: закрой его перед следующим прогоном"
  store_project $work "$REPO/Результаты моделей/$dest/$pid"
  exit $code
fi

# модели часто пишут проект из нескольких файлов и собирают его в один html: тогда рядом
# лежат шаблон и сборка. Берём самый большой файл: в сборке встроены библиотеки и код.
htmls=(${(f)"$(find $work -name '*.html' -not -path '*/node_modules/*' 2>/dev/null)"})
htmls=(${htmls:#})
if (( ${#htmls} )); then
  best=(${(f)"$(ls -S -- $htmls | head -1)"})
  cp $best $target && print -- "result:  $best -> $target"
  (( ${#htmls} > 1 )) && { print -- "         html было ${#htmls}, взят самый большой, остальные:"; print -l -- "  "${^htmls:#$best}; }
  # сборка должна работать одна: ссылки на соседние файлы потеряются при копировании
  locals=(${(f)"$(grep -oiE '(src|href)="[^"#:]+\.(js|css|png|jpg|woff2?|ttf|json|glb|gltf|wav|mp3|ogg)"' $best | sort -u)"})
  (( ${#locals} )) && { print -- "         ВНИМАНИЕ: в файле ссылки на локальные файлы, вне папки прогона они не откроются:"; print -l -- "  "$^locals; }
else
  print -- "result:  html не найден, ничего не скопировано"
fi
exit $code
