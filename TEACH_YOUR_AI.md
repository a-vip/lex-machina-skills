# How to Use Lex Machina & Teach Any AI Legal Precision (`TEACH_YOUR_AI.md`)

Whether you are a **practicing lawyer or compliance officer with zero coding experience**, a **legal researcher**, or an **AI engineer building autonomous agents**, you can connect or teach any AI model the Lex Machina v3.1 planetary corpus and anti-hallucination guardrails in **under 60 seconds** — with **Zero Data Retention (ZDR)** and **zero local corpus downloads**.

---

## Option 1: No-Code Web Workbench (Lawyers, Policy Teams & Researchers)

Open **[https://a-vip.github.io/lex-machina/](https://a-vip.github.io/lex-machina/)** directly in any browser (everything runs 100% client-side; no prompts or documents ever leave your browser):

1. **Tab 1 — Corpus & Case Law Explorer**: Read verbatim primary articles, recitals, annexes, and CJEU/ICJ operative holdings with cryptographic SHA-256 provenance digests.
2. **Tab 2 — UK↔US BM25 Search**: Search across 27 global instruments without worrying about spelling differences (`categorisation` vs `categorization`, `defence` vs `defense`) or acronyms (`FRIA`, `SCHUFA`, `IMDA`, `CRA`).
3. **Tab 3 — Concordance Redline Diff**: Compare legislative drafts across renumbered articles (e.g., EU AI Act 2021 Proposal Art. 52 → Final OJ Art. 50).
4. **Tab 4 — Bitemporal Enforceability Calculator**: Check exact legal enforceability on any date (`as_of_date` + `placed_on_market_date`), incorporating EU Digital Omnibus `2026/1744`, revoked US `EO 14110`, and pending Brazil `PL 2338/2023`.
5. **Tab 5 — Live Quote & ABA 512 Verifier**: Paste any draft memo or AI response to live-verify every cited article and character-for-character verbatim quote (`"..."`).
6. **Tab 7 — Connect & Teach Your AI**: 1-click copy a dynamically updated **No-Code Legal Grounding Prompt** to paste straight into **ChatGPT Custom Instructions**, **Claude Projects**, or **Gemini Gems**.
7. **Tab 8 — Live Radar, Fact-Check & Self-Learning Flywheel**: Inspect live government/court feed scans and report any missing law or AI hallucination.

---

## Option 2: Claude Code (Full 6 Skills + Live Edge MCP + Automatic ABA 512 Hook)

Run these two commands inside Claude Code:
```bash
/plugin marketplace add a-vip/lex-machina-skills
/plugin install lex-machina@lex-machina-marketplace
```
This installs:
- All **6 `agentskills.io` legal skills** (`eu-ai-act-auditor`, `legislative-intent-detective`, `ihl-weapons-review-sentinel`, `transatlantic-regulatory-crosswalk`, `cyber-treaty-compliance-auditor`, `cjeu-icj-precedent-counsel`),
- The zero-install remote Edge MCP connection (`https://lex-machina.aviperera0.workers.dev/mcp`), and
- The deterministic **`PostToolUse` citation verifier hook** (`hooks/hooks.json` → `scripts/verify_memo_citations.py`), which automatically blocks fabricated article numbers, stale `EO 14110` claims, pre-Omnibus Annex III dates, and premature Brazil `PL 2338` enactment claims.

---

## Option 3: Cursor, Windsurf, Claude Desktop, Antigravity & Any Streamable HTTP MCP Client

Add this block to your MCP configuration file (`.mcp.json`, `mcp_config.json`, or `claude_desktop_config.json`):
```json
{
  "mcpServers": {
    "lex-machina": {
      "type": "http",
      "url": "https://lex-machina.aviperera0.workers.dev/mcp"
    }
  }
}
```
- **Verify connection**: Open `https://lex-machina.aviperera0.workers.dev/health` (returns HTTP 200 JSON with live version, 9 tools, 4 prompts, and 7 resources including `lex://regulatory-radar` and `lex://drift-audit`).
- **Teach the agent the skills**: Drop any relevant `skills/<skill-name>/SKILL.md` file from this repository into your workspace's `.cursor/rules/`, `.claude/skills/`, or agent skills directory.

---

## Option 4: ChatGPT / Claude Projects / Gemini Gems (No MCP Required)

1. Open **[Tab 7 ("Connect & Teach Your AI")](https://a-vip.github.io/lex-machina/)** and click **Copy Universal AI Legal Skill Prompt**.
2. Paste it into:
   - **ChatGPT**: *Explore GPTs → Create → Instructions* (or *Settings → Personalization → Custom Instructions*),
   - **Claude Web**: *Projects → Project Instructions*, or
   - **Gemini**: *Gem Manager → New Gem → Instructions*.
3. Optionally upload any of the 6 `SKILL.md` files from `skills/` plus our FIRAC memo template (`templates/legal_memorandum_template.md`) as Project Knowledge.
4. Before sending any AI-drafted legal memo to a client or regulator, paste the draft into **[Tab 5 (Live Quote & ABA 512 Verifier)](https://a-vip.github.io/lex-machina/)** for a 100% browser-local citation and quote check.

---

## How the Continuous Self-Expanding & Self-Learning Loop Works

Lex Machina never relies on unverified AI self-rewriting (which causes compounding legal hallucinations). Instead, it improves continuously through **three verified cloud loops** on GitHub Actions:

1. **Loop 1 — Upstream Drift & Fact-Check Watchdog (Tuesdays & Fridays, 05:00 UTC)**  
   Audits every official government/court URL across all 27+ instruments against recorded SHA-256 digests. If an official gazette publishes an amendment/corrigendum (or unblocks a direct PDF), Workflow 07 automatically invalidates only that stage's cache and refreshes the corpus.
2. **Loop 2 — Automated Official Regulatory Discovery Radar (Tuesdays & Fridays, 05:00 UTC)**  
   Polls free official APIs (**EUR-Lex CELLAR SPARQL**, **US Federal Register API**, **UK Legislation.gov.uk Atom**, **CourtListener**, and **CoE CETS 225 Treaty Tracker**) across Global AI Law, Cyber Law, Data Protection, IHL, and Tech Case Law, opening deduplicated review issues with ready-to-verify `catalog.json` stubs.
3. **Loop 3 — Verified Hallucination-to-Regression Self-Learning Flywheel (Sundays, 06:00 UTC + Instant on `verified-failure` label)**  
   Whenever a scheduled LLM trial (Workflow 06) or a user report catches an AI legal mistake:
   - Submit it via **[Report an AI Legal Hallucination](https://github.com/a-vip/lex-machina/issues/new?template=report-hallucination.yml)** (or propose a newly enacted law via **[Propose a New Global Law](https://github.com/a-vip/lex-machina/issues/new?template=propose-new-law.yml)**).
   - Once verified (`verified-failure`), Workflow 08 automatically logs the failure, synthesizes a **permanent regression test** in `evals/lexmachina_bench.jsonl`, generates a targeted `SKILL.md` / verifier guardrail proposal, runs the full benchmark (requiring ≥98% pass rate), and opens a clean Pull Request so the entire system permanently eliminates that class of hallucination.
