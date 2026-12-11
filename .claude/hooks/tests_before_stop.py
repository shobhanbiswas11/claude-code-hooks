#!/usr/bin/env python3
"""Stop hook: Claude can't say "done" while the test suite is red.
Runs pytest when Claude tries to stop; if it fails, blocks the stop and
hands Claude the failures. Lets it stop the second time round
(stop_hook_active) so a test it can't fix doesn't loop forever."""
import json, os, subprocess, sys

event = json.load(sys.stdin)
if event.get("stop_hook_active"):
    sys.exit(0)                       # already pushed back once: let it stop and report
run = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "--no-header"],
                     cwd=os.environ.get("CLAUDE_PROJECT_DIR", "."),
                     capture_output=True, text=True, timeout=300)
if run.returncode in (0, 5) or "No module named pytest" in run.stderr:
    sys.exit(0)                       # green, no tests, or no pytest in this python
tail = "\n".join((run.stdout + run.stderr).strip().splitlines()[-25:])
print(json.dumps({"decision": "block",
                  "reason": "The test suite fails, so the task is not done. "
                            "Fix the code (not the tests) until pytest passes, "
                            "or explain to the user why you can't.\n\n" + tail}))
