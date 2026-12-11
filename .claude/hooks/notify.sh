#!/usr/bin/env bash
# Notification: ping me when Claude is waiting (a permission prompt or idle input).
msg=$(jq -r '.message // "Claude Code needs you"')
title="Claude Code · $(basename "${CLAUDE_PROJECT_DIR:-$PWD}")"
if command -v osascript >/dev/null; then
  osascript -e "display notification \"${msg//\"/}\" with title \"${title//\"/}\" sound name \"Glass\""
elif command -v notify-send >/dev/null; then
  notify-send "$title" "$msg"
else
  printf '\a'
fi
exit 0
