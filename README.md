# synapse-web

Playwright + Python orchestrator for batch URL snapshots with a local log viewer.

- Batch run: `py upgrade_agent.py --batch logs\batch_urls.txt`
- Worker check: `py clones\snapshot_worker\run_worker.py --tail 5`
- Web viewer: open `dashboard.html` and load `logs\last_browse.json` or `logs\history.jsonl`
- Logs: `logs\last_browse.json`, `logs\history.jsonl` (git-ignored)
