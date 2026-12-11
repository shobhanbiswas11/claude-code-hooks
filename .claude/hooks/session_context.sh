#!/usr/bin/env bash
# SessionStart: tell Claude what it can't see in git: the open TODOs and
# whether the tests pass right now. (Claude Code already gives it the branch
# and recent commits.) Plain stdout from this hook goes into Claude's context.
cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0
if [ -f TODO.md ]; then
  echo "Open TODOs (TODO.md):"; grep -E '^- \[ \]' TODO.md | head -15
fi
result=$(python3 -m pytest -q --no-header 2>&1 | tail -1)
echo "Test suite at session start: ${result:-could not run pytest}"
exit 0
