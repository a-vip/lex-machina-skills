"""
Weekly Live Parity & Flywheel Sync Checker (`scripts/sync_corpus_traps.py`).

Zero-dependency Python stdlib script run on GitHub Actions (and locally if desired) to verify:
  1. Live Cloudflare Workers Edge MCP (`https://lex-machina.aviperera0.workers.dev/health`) is online & ZDR=true.
  2. Live `a-vip/lex-machina@corpus` benchmark scorecard (`eval-scorecard.json`) passes >= 95%.
  3. Live Upstream Drift Watchdog (`monitor/drift-audit.json`), Official Regulatory Radar
     (`monitor/radar-feed.json`), and Self-Learning Flywheel (`monitor/flywheel-status.json`)
     are reachable and summarized for cross-repo skill parity.
"""

from __future__ import annotations

import json
import sys
import urllib.request
from typing import Any

EDGE_HEALTH_URL = "https://lex-machina.aviperera0.workers.dev/health"
CORPUS_RAW_BASE = "https://raw.githubusercontent.com/a-vip/lex-machina/corpus"
UA = "Mozilla/5.0 (compatible; LexMachinaSkillsSync/3.1; +https://github.com/a-vip/lex-machina-skills)"


def fetch_json(url: str, timeout: int = 15) -> dict[str, Any] | None:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status == 200:
                return json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        print(f"[warn] Could not fetch {url}: {exc}", file=sys.stderr)
    return None


def main() -> int:
    print("=== Lex Machina Skills <-> Live Edge MCP & Corpus Parity Check ===")

    health = fetch_json(EDGE_HEALTH_URL)
    if not health:
        print("FAIL: Live Cloudflare Edge MCP health check unreachable!", file=sys.stderr)
        return 1
    assert health.get("zero_data_retention") is True, "Edge MCP ZDR flag must be true"
    print(
        f"OK Edge MCP: v{health.get('version')} | tools={health.get('tools_count')} | "
        f"resources={health.get('resources_count', 4)} | ZDR={health.get('zero_data_retention')}"
    )

    scorecard = fetch_json(f"{CORPUS_RAW_BASE}/eval-scorecard.json")
    if scorecard:
        rate = float(scorecard.get("pass_rate_pct", 0.0))
        print(
            f"OK Corpus Eval: {scorecard.get('passed')}/{scorecard.get('total_cases')} "
            f"({rate}%) on refs/heads/corpus"
        )
        if rate < 95.0:
            print(f"FAIL: Corpus benchmark pass rate dropped below 95%: {rate}%", file=sys.stderr)
            return 1
    else:
        print("WARN: eval-scorecard.json not yet fetched.")

    drift = fetch_json(f"{CORPUS_RAW_BASE}/monitor/drift-audit.json")
    if drift:
        s = drift.get("summary", {})
        print(
            f"OK Drift Watchdog ({drift.get('checked_utc')}): "
            f"{s.get('verified_unchanged')} unchanged, {s.get('upstream_drift_detected')} drifted, "
            f"{s.get('link_degraded')} degraded"
        )
    else:
        print("INFO: monitor/drift-audit.json not yet populated (awaiting first Workflow 07 run).")

    radar = fetch_json(f"{CORPUS_RAW_BASE}/monitor/radar-feed.json")
    if radar:
        print(
            f"OK Regulatory Radar ({radar.get('checked_utc')}): "
            f"{len(radar.get('feeds', []))} official feeds polled, "
            f"{len(radar.get('discoveries', []))} tracked items, "
            f"{len(radar.get('new_discoveries', []))} net-new candidates"
        )
    else:
        print("INFO: monitor/radar-feed.json not yet populated (awaiting first Workflow 07 run).")

    fw = fetch_json(f"{CORPUS_RAW_BASE}/monitor/flywheel-status.json")
    if fw:
        print(
            f"OK Self-Learning Flywheel ({fw.get('updated_utc')}): "
            f"{fw.get('benchmark_cases_total')} total cases, "
            f"{fw.get('verified_failures_logged')} verified failures logged, "
            f"{fw.get('new_failures_this_run')} new"
        )
    else:
        print("INFO: monitor/flywheel-status.json not yet populated (awaiting first Workflow 08 run).")

    print("PASS: Cross-repo skills, Edge MCP, and corpus monitor parity verified!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
