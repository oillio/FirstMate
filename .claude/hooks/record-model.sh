#!/bin/sh
# Claude Code hook for SessionStart and PostModelSwitch.
# Records each model of this session, one line per model, so
# stamp-commit-model.sh can read them. The last line is the current model.
# SessionStart gives "model" (not always). PostModelSwitch gives "to_model",
# also after an automatic fallback. This hook never blocks.

input=$(cat)

# A fresh clone (for example a cloud session) has no git hooks. Install them,
# so that each commit gets its Model: trailer. Same as "make hooks".
# [VERIFY] that cloud sessions run this hook.
if [ -z "$(git -C "${CLAUDE_PROJECT_DIR:-.}" config core.hooksPath 2>/dev/null)" ]; then
  git -C "${CLAUDE_PROJECT_DIR:-.}" config core.hooksPath tools/git-hooks 2>/dev/null
fi
session=$(printf '%s' "$input" | jq -r '.session_id // empty' 2>/dev/null)
model=$(printf '%s' "$input" | jq -r '.to_model // .model // empty' 2>/dev/null)
[ -n "$session" ] && [ -n "$model" ] || exit 0

cd "${CLAUDE_PROJECT_DIR:-.}" 2>/dev/null || exit 0
dir="$(git rev-parse --git-common-dir 2>/dev/null)/firstmate/sessions" || exit 0
mkdir -p "$dir" 2>/dev/null && printf '%s\n' "$model" >> "$dir/$session"
exit 0
