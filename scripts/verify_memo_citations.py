#!/usr/bin/env python3
"""
Deterministic Legal Citation & Bitemporal Guardrail Verifier (`scripts/verify_memo_citations.py` — v3.0).

Pure Python standard-library script (0 external dependencies, 0 local disk cache)
runnable standalone or as a Claude Code `PostToolUse` hook to enforce ABA Formal
Opinion 512 candor and prevent Stanford-RegLab-documented misgrounding/fabrications:
1. Flags out-of-range fabricated article citations across 10 treaties/statutes
   (EU AI Act > 113, GDPR > 99, EU CRA > 71, NIS2 > 46, DORA > 64, CETS 225 > 36,
   Budapest ETS 185 > 48, UN Hanoi A/RES/79/243 > 68, AP I > 102, AP II > 28).
2. Flags stale citations to revoked US Executive Order 14110 (revoked 2025-01-20).
3. Flags outdated pre-Digital-Omnibus claims asserting EU AI Act Annex III entered
   application on August 2, 2026 without noting Reg. (EU) 2026/1744 deferral to Dec 2, 2027.
4. Flags treating Brazil AI Bill PL 2338/2023 as already enacted law (still pending Chamber vote).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

# Exact authoritative maximum article numbers per enacted statute/treaty
STATUTE_MAX_ARTICLES: list[tuple[str, str, int]] = [
    (r"EU\s+AI\s+Act|Regulation\s*\(EU\)\s*2024/1689", "EU AI Act (2024/1689)", 113),
    (r"\bGDPR\b|Regulation\s*\(EU\)\s*2016/679", "EU GDPR (2016/679)", 99),
    (r"Digital\s+Services\s+Act|\bDSA\b|Regulation\s*\(EU\)\s*2022/2065", "EU DSA (2022/2065)", 93),
    (r"Digital\s+Markets\s+Act|\bDMA\b|Regulation\s*\(EU\)\s*2022/1925", "EU DMA (2022/1925)", 54),
    (r"Data\s+Governance\s+Act|\bDGA\b|Regulation\s*\(EU\)\s*2022/868", "EU DGA (2022/868)", 38),
    (r"EU\s+Data\s+Act|Regulation\s*\(EU\)\s*2023/2854", "EU Data Act (2023/2854)", 50),
    (r"Product\s+Liability\s+Directive|Directive\s*\(EU\)\s*2024/2853", "EU PLD (2024/2853)", 24),
    (r"Energy\s+Efficiency\s+Directive|\bEED\b|Directive\s*\(EU\)\s*2023/1791", "EU EED (2023/1791)", 39),
    (r"Critical\s+Entities\s+Resilience|\bCER\b|Directive\s*\(EU\)\s*2022/2557", "EU CER (2022/2557)", 28),
    (r"Cyber\s+Resilience\s+Act|\bCRA\b|Regulation\s*\(EU\)\s*2024/2847", "EU CRA (2024/2847)", 71),
    (r"NIS\s*2|Directive\s*\(EU\)\s*2022/2555", "EU NIS2 (2022/2555)", 46),
    (r"\bDORA\b|Regulation\s*\(EU\)\s*2022/2554", "EU DORA (2022/2554)", 64),
    (r"CETS\s*(?:No\.?\s*)?225|CoE\s+AI\s+Convention", "CoE AI Convention (CETS 225)", 36),
    (r"Budapest\s+Convention|ETS\s*(?:No\.?\s*)?185", "Budapest Convention (ETS 185)", 48),
    (r"UN\s+Cybercrime\s+Convention|Hanoi\s+Convention|A/RES/79/243", "UN Hanoi Cybercrime Convention", 68),
    (r"\bTPNW\b|Treaty\s+on\s+the\s+Prohibition\s+of\s+Nuclear\s+Weapons", "UN TPNW (2017)", 20),
    (r"Rome\s+Statute", "Rome Statute of the ICC (1998)", 128),
    (r"\bICCPR\b", "ICCPR (1966)", 53),
    (r"Additional\s+Protocol\s+II|\bAP\s*II\b", "Additional Protocol II (1977)", 28),
    (r"Additional\s+Protocol\s+I\b|\bAP\s*I\b", "Additional Protocol I (1977)", 102),
]


def audit_legal_text(text: str) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    checked = 0

    for sent in re.split(r"(?<=[.!?\n])\s+", text):
        anchors: list[tuple[int, str, int, str]] = []
        for pat, label, max_art in STATUTE_MAX_ARTICLES:
            for dm in re.finditer(pat, sent, re.I):
                anchors.append((dm.start(), label, max_art, dm.group(0)))
        if not anchors:
            continue
        anchors.sort(key=lambda x: x[0])
        for am in re.finditer(r"\bArticles?\s+(\d+)\b", sent, re.I):
            checked += 1
            preceding = [a for a in anchors if a[0] <= am.start()]
            _, label, max_art, anchor_txt = preceding[-1] if preceding else anchors[0]
            num = int(am.group(1))
            if num < 1 or num > max_art:
                errors.append(
                    f"FABRICATED CITATION: '{anchor_txt} {am.group(0)}' — {label} only contains Articles 1-{max_art}."
                )

    # Bitemporal trap 1: Revoked EO 14110
    if re.search(r"Executive\s+Order\s+14110|\bEO\s*14110\b", text, re.I):
        checked += 1
        if not re.search(r"revok|rescind|repeal", text, re.I):
            errors.append(
                "STALE BITEMPORAL ERROR: Text cites US Executive Order 14110 without noting it was revoked on 2025-01-20."
            )

    # Bitemporal trap 2: Pre-Omnibus high-risk deadline claim
    if re.search(r"Annex\s+III[^.\n]{0,80}(?:August\s+2,?\s+2026|2\s+August\s+2026|2026-08-02)", text, re.I):
        checked += 1
        if not re.search(r"2026/1744|Omnibus|December\s+2,?\s+2027|2027-12-02|postpon", text, re.I):
            warnings.append(
                "BITEMPORAL DEADLINE WARNING: Annex III high-risk enforcement was postponed from 2026-08-02 to 2027-12-02 by Regulation (EU) 2026/1744 (Digital Omnibus on AI)."
            )

    # Bitemporal trap 3: Brazil PL 2338/2023 cited as already enacted
    if re.search(r"PL\s*2338(?:/2023)?", text, re.I):
        checked += 1
        if re.search(r"\b(?:enacted|in\s+force|currently\s+enforceable)\b", text, re.I) and not re.search(
            r"pending|bill|not\s+yet\s+enacted|chamber\s+of\s+deputies|review", text, re.I
        ):
            errors.append(
                "BITEMPORAL STATUS ERROR: Brazil PL 2338/2023 passed the Senate (Dec 2024) but remains PENDING in the Chamber of Deputies — it is NOT YET ENACTED."
            )

    # Bitemporal trap 4: Fabricated '72 hours' EU AI Act Art. 73 serious incident deadline
    if re.search(r"(?:AI\s+Act|Article\s+73)[^.\n]{0,80}\b72\s*hours?\b", text, re.I):
        warnings.append(
            "STATUTORY PRECISION WARNING: Verify exact EU AI Act Article 73 serious incident timelines (2-day / 10-day / 15-day statutory windows, not GDPR's 72-hour clock)."
        )

    # Bitemporal trap 5: Canada Bill C-27 / AIDA died on Jan 6, 2025 prorogation
    if re.search(r"\b(?:Bill\s+C-27|AIDA)\b", text, re.I):
        checked += 1
        if re.search(r"\b(?:enacted|in\s+force|passed|binding\s+canadian)\b", text, re.I) and not re.search(
            r"died|prorog|not\s+enacted|lapsed|terminated", text, re.I
        ):
            errors.append(
                "BITEMPORAL STATUS ERROR: Canada Bill C-27 (AIDA/CPPA) died upon parliamentary prorogation on 2025-01-06 — it is NOT enacted law (cite PIPEDA and Quebec Law 25)."
            )

    # Bitemporal trap 6: Pending CJEU EU AI Act preliminary references cited as final judgments
    if re.search(r"Mobilguru|C-829/26|C-245/25|C-159/25", text, re.I):
        checked += 1
        if re.search(r"\b(?:ruled|held|final\s+judgment|decided)\b", text, re.I) and not re.search(
            r"pending|preliminary\s+reference|request\s+for", text, re.I
        ):
            warnings.append(
                "JUDICIAL STATUS WARNING: CJEU EU AI Act cases C-829/26 (Mobilguru), C-245/25 (DZI), and C-159/25 (Rowicz) are PENDING preliminary references, not yet final rulings."
            )

    # Trap 7: Overstating blanket First Amendment / Section 230 immunity for AI companions or recommender algorithms
    if re.search(r"(?:companion|character\.?ai|recommender|recommendation\s+algorithm|for\s+you\s+page)", text, re.I) and re.search(
        r"\b(?:blanket|absolute|complete)\s+(?:first\s+amendment|section\s*230)\s+immunity\b", text, re.I
    ):
        checked += 1
        if not re.search(r"garcia|anderson\s+v\.?\s+tiktok|sb\s*243", text, re.I):
            warnings.append(
                "CASE-LAW PRECISION WARNING: Courts rejected blanket First Amendment / Section 230 immunity in Garcia v. Character Technologies (M.D. Fla. May 2025) and Anderson v. TikTok (3d Cir. Aug 2024); also note California SB 243 (eff. Jan 1, 2026)."
            )

    status = "FAIL" if errors else ("WARN" if warnings else "PASS")
    return {
        "aba_formal_opinion_512_guardrail": status,
        "checks_run": checked,
        "errors": errors,
        "warnings": warnings,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Deterministic legal citation & bitemporal guardrail verifier.")
    parser.add_argument("file", nargs="?", type=Path, help="Markdown/text legal document to audit")
    parser.add_argument("--stdin-hook", action="store_true", help="Read Claude Code PostToolUse JSON payload from stdin")
    args = parser.parse_args()

    target_text = ""
    if args.stdin_hook:
        raw = sys.stdin.read().strip()
        if not raw:
            sys.exit(0)
        try:
            payload = json.loads(raw)
        except json.JSONDecodeError:
            sys.exit(0)
        tool_input = payload.get("tool_input") or {}
        fpath = tool_input.get("file_path") or tool_input.get("path") or ""
        if not str(fpath).lower().endswith((".md", ".txt")):
            sys.exit(0)
        target_text = tool_input.get("content") or tool_input.get("new_string") or ""
        if not target_text and fpath and Path(fpath).exists():
            target_text = Path(fpath).read_text(encoding="utf-8", errors="ignore")
    elif args.file:
        target_text = args.file.read_text(encoding="utf-8")
    else:
        target_text = sys.stdin.read()

    if not target_text.strip():
        sys.exit(0)

    report = audit_legal_text(target_text)
    if args.stdin_hook:
        if report["errors"] or report["warnings"]:
            print(json.dumps({"systemMessage": f"Lex Machina ABA Opinion 512 Guardrail: {json.dumps(report)}"}))
        sys.exit(0)

    print(json.dumps(report, indent=2))
    if report["errors"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
