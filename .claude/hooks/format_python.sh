#!/usr/bin/env bash
# PostToolUse on Edit|Write: format the file Claude just changed, then lint it.
# Lint problems go back to Claude (exit 2 + stderr) so it fixes them in the same turn.
file=$(jq -r '.tool_input.file_path // empty')
[[ "$file" == *.py && -f "$file" ]] || exit 0
command -v ruff >/dev/null || exit 0      # no ruff installed: do nothing
ruff format --quiet "$file"
if ! problems=$(ruff check --quiet --output-format concise --select E,F,B "$file" 2>&1); then
  echo "ruff found problems in $file (the file is already formatted):" >&2
  echo "$problems" >&2
  exit 2
fi
exit 0
