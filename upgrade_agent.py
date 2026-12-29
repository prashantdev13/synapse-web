import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
from datetime import datetime

PW_PKG_DEFAULT = r"C:\Users\prash\Downloads\noca-controllers-windows-v0.0.2\node_modules\playwright"

def propose_skill(title, instructions):
    os.makedirs("pending_changes", exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    proposal_path = "pending_changes/upgrade_proposal.md"
    content = (
        f"# SYNAPSE-X Upgrade Proposal ({ts})\n"
        f"Title: {title}\n"
        f"Target: skills/custom_skill.md\n\n"
        f"## Proposed Skill Content\n{instructions}\n"
    )
    with open(proposal_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"[OK] Upgrade proposal saved to {proposal_path}")

def apply_proposal():
    proposal_path = "pending_changes/upgrade_proposal.md"
    if not os.path.exists(proposal_path):
        print("[!] No upgrade_proposal.md found.")
        return
    with open(proposal_path, "r", encoding="utf-8") as f:
        text = f.read()
    marker = "## Proposed Skill Content\n"
    if marker not in text:
        print("[!] Could not parse proposal content.")
        return
    body = text.split(marker, 1)[1].strip()
    os.makedirs("skills", exist_ok=True)
    target = "skills/custom_skill.md"
    with open(target, "w", encoding="utf-8") as f:
        f.write(body + "\n")
    print(f"[OK] Applied proposal into {target}")

def spawn_clone(name):
    safe_name = "".join(c for c in name if c.isalnum() or c in ("-", "_")).strip()
    if not safe_name:
        print("[!] Invalid clone name.")
        return
    dest = os.path.join("clones", safe_name)
    if os.path.exists(dest):
        print(f"[!] Clone '{safe_name}' already exists at {dest}")
        return
    os.makedirs(os.path.join(dest, "skills"), exist_ok=True)
    os.makedirs(os.path.join(dest, "pending_changes"), exist_ok=True)

    for fname in ["config.json", "run_agent.py"]:
        if os.path.exists(fname):
            shutil.copy2(fname, os.path.join(dest, fname))

    mem = {
        "clone_name": safe_name,
        "parent": "SYNAPSE-X",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "summary": "Freshly cloned module.",
        "recent_notes": []
    }
    with open(os.path.join(dest, "memory.json"), "w", encoding="utf-8") as f:
        json.dump(mem, f, indent=2, ensure_ascii=False)

    for skill_file in ["digest.md", "custom_skill.md"]:
        src = os.path.join("skills", skill_file)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(dest, "skills", skill_file))

    print(f"[OK] Spawned clone '{safe_name}' at {dest}")

def browse_url(url):
    env = os.environ.copy()
    env.setdefault("PW_PKG_PATH", PW_PKG_DEFAULT)
    try:
        proc = subprocess.run(["node", "index.js", url], env=env, text=True, encoding="utf-8", errors="replace", capture_output=True, timeout=30)
    except subprocess.TimeoutExpired:
        print(f"[!] Timeout (30s): {url}")
        return 124
    out = proc.stdout.strip()
    if out:
        print(out)
        os.makedirs("logs", exist_ok=True)
        try:
            parsed_data = json.loads(out)
        except Exception:
            parsed_data = None
        record = {
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "url": url,
            "returncode": proc.returncode,
            "data": parsed_data,
            "output": out,
        }
        with open("logs/last_browse.json", "w", encoding="utf-8") as f:
            json.dump(record, f, indent=2, ensure_ascii=False)
        with open("logs/history.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    if proc.returncode != 0:
        print(f"[!] Browser failed ({proc.returncode}): {proc.stderr.strip()}")
    return proc.returncode

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--propose", nargs=2, metavar=("TITLE", "TEXT"), help="Save a safe skill upgrade proposal")
    parser.add_argument("--apply", action="store_true", help="Apply pending_changes/upgrade_proposal.md into skills/")
    parser.add_argument("--clone", metavar="NAME", help="Spawn a modular clone under clones/<NAME>")
    parser.add_argument("--browse", metavar="URL", help="Run Playwright index.js for a URL")
    parser.add_argument("--batch", metavar="URLS_OR_FILE", help="Comma-separated URLs or .txt file")
    args = parser.parse_args()

    if args.propose:
        propose_skill(args.propose[0], args.propose[1])
    elif args.apply:
        apply_proposal()
    elif args.clone:
        spawn_clone(args.clone)
    elif args.browse:
        browse_url(args.browse)
    elif args.batch:
        raw = args.batch.strip()
        fp = Path(raw)
        if fp.is_file():
            urls = [ln.lstrip("\ufeff").strip() for ln in fp.read_text(encoding="utf-8-sig").splitlines() if ln.lstrip("\ufeff").strip() and not ln.lstrip("\ufeff").strip().startswith("#")]
        else:
            urls = [u.strip() for u in raw.split(",") if u.strip()]
        ok = 0
        fail = 0
        for u in urls:
            rc = browse_url(u)
            if rc == 0:
                ok += 1
            else:
                fail += 1
        failed = [u for u in urls if False]
        print(f"[batch-summary] {ok}/{len(urls)} ok, {fail} failed")
    else:
        print("Use --propose TITLE TEXT | --apply | --clone NAME | --browse URL")

if __name__ == "__main__":
    main()





