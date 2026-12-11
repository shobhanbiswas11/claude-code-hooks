#!/usr/bin/env python3
"""PreToolUse on Bash: deny commands you never want an agent to run,
and ask you first for the ones that are fine only sometimes."""
import json, re, sys

DENY = [
    (r"\brm\s+(-[a-zA-Z]+\s+)*-?[a-zA-Z]*[rR][a-zA-Z]*\s+(-[a-zA-Z]+\s+)*[\"']?(/|~|\$HOME|\$\{HOME\}|\.\.)/?\*?[\"']?(\s|;|&|$)",
     "recursive delete of /, ~ or a parent folder"),
    (r"\bgit\s+push\b[^;&|]*(\s--force(?!-with-lease)\b|\s-f\b|\s\+\S)", "force push (use --force-with-lease, and ask the user)"),
    (r"\bgit\s+reset\s+--hard\b", "git reset --hard throws away uncommitted work"),
    (r"\bgit\s+clean\s+-[a-zA-Z]*f", "git clean -f deletes untracked files"),
    (r"\b(curl|wget)\b[^|]*\|\s*(sudo\s+)?(ba|z)?sh\b", "piping a download into a shell"),
    (r"\b(psql|mysql|mariadb|sqlite3|duckdb)\b.*\b(DROP\s+(TABLE|DATABASE)|TRUNCATE)\b", "destructive SQL"),
    (r"\bchmod\s+-R\s+777\b", "chmod -R 777"),
]
ASK = [
    (r"\bgit\s+(checkout|restore)\s+(--\s+)?\.(\s|$)", "discards uncommitted changes"),
    (r"\bgit\s+push\b", "pushes to a remote"),
    (r"\b(npm|pnpm|yarn)\s+publish\b|\btwine\s+upload\b", "publishes a package"),
    (r"\b(terraform|tofu)\s+(apply|destroy)\b|\bcdk\s+(deploy|destroy)\b", "changes cloud infrastructure"),
]


def out(decision: str, reason: str):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse",
          "permissionDecision": decision, "permissionDecisionReason": reason}}))
    sys.exit(0)


cmd = json.load(sys.stdin).get("tool_input", {}).get("command", "")
for pattern, what in DENY:
    if re.search(pattern, cmd, re.IGNORECASE):
        out("deny", f"Blocked: {what}. Find a safer way or explain to the user why it is needed.")
for pattern, what in ASK:
    if re.search(pattern, cmd, re.IGNORECASE):
        out("ask", f"This command {what}. Check it before it runs.")
sys.exit(0)
