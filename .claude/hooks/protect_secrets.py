#!/usr/bin/env python3
"""PreToolUse: keep secrets out of the model's context.
Denies Read/Edit/Write/Grep on secret files and shell commands that print them."""
import json, re, sys
from fnmatch import fnmatch

SECRETS = [".env", ".env.*", "*.pem", "*.key", "id_rsa*", "id_ed25519*", "*.p12",
           "credentials", "*credentials.json", "secrets.json", "secrets.y*ml", "secrets.toml"]
ALLOWED = [".env.example", ".env.sample"]          # templates are fine to read
SHELL_SHOW = re.compile(r"(^|[\s|;&(])(cat|less|more|head|tail|bat|grep|rg|awk|sed|cp|diff|cmp|base64|xxd|"
                        r"strings|source|\.|python3?|node|ruby|perl)\s")


def is_secret(path: str) -> bool:
    name = path.rstrip("/").split("/")[-1]
    if name in ALLOWED:
        return False
    return any(fnmatch(name, p) for p in SECRETS) or "/.aws/" in path or "/.ssh/" in path


def deny(reason: str):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse",
          "permissionDecision": "deny", "permissionDecisionReason": reason}}))
    sys.exit(0)


call = json.load(sys.stdin)
tool, args = call.get("tool_name", ""), call.get("tool_input", {})
why = ("Secret files (.env, keys, credentials) must not be read or printed. "
       "Use .env.example for variable names, or ask the user for the value you need.")

if tool in ("Read", "Edit", "Write"):
    if is_secret(args.get("file_path", "")):
        deny(f"{args.get('file_path')}: {why}")
elif tool == "Grep":
    glob = args.get("glob", "")
    if is_secret(args.get("path", "")) or (
            not glob.startswith("!") and re.search(r"\.env|\.pem|\.key|credentials|id_rsa|id_ed25519|secrets\.", glob)):
        deny(why)
elif tool == "Bash":
    cmd = args.get("command", "")
    # "--exclude=.env" and "!.env" keep secrets out of a search: not a read
    scan = re.sub(r"--exclude(-dir)?=\S+|!\S+", " ", cmd)
    tokens = re.findall(r"[\w./~*-]+", scan)
    if any(is_secret(t) for t in tokens) and SHELL_SHOW.search(scan + " "):
        deny(f"This command would show a secret file. {why}")
    if re.search(r"(^|[|;&]\s*)(printenv|env)\s*($|[|;&])", cmd):
        deny(f"Dumping all environment variables can leak keys. {why}")
sys.exit(0)
