# synapse-web

Playwright + Python orchestrator for URL snapshots.

- Run: py upgrade_agent.py --batch logs\batch_urls.txt
- Verify: py clones\snapshot_worker\run_worker.py --tail 5
- Logs: logs\last_browse.json, logs\history.jsonl (git-ignored)
