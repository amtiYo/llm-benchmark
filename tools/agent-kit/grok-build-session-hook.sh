#!/bin/bash
# Хук Epic SessionStart (формат Claude Code) для Grok Build (бывший Cursor).
# Grok Build запускает хук не в папке проекта и ждёт {"additional_context": "..."},
# а хук Epic ищет .uproject от $PWD и печатает hookSpecificOutput.additionalContext.
#   bash grok-build-session-hook.sh <путь к unreal-context.sh>
cd "${CURSOR_PROJECT_DIR:-$PWD}" && out=$(bash "$1" < /dev/null) || exit 0
[ -n "$out" ] || exit 0
printf '%s' "$out" | /usr/bin/python3 -I -c 'import json, sys
c = json.load(sys.stdin).get("hookSpecificOutput", {}).get("additionalContext")
print(json.dumps({"additional_context": c}) if c else "{}")'
