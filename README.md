# Skills For Real Decisions

[![skills.sh](https://skills.sh/b/Reddirector/reddirectorskills)](https://skills.sh/Reddirector/reddirectorskills)

Agent skills built for real-world decisions — not top-snippet guesses.

These skills are small, composable, agent-agnostic, and backed by deterministic checks. They work with Antigravity, Claude Code, Codex, Gemini CLI, Cursor, Windsurf, GitHub Copilot, and any agent supporting the open `SKILL.md` standard.

## Installation (30-second setup)

A plugin updates itself. [skills.sh](https://skills.sh/Reddirector/reddirectorskills) copies editable files into your project, and you update them by hand. Pick one per agent, because installing both gives you every skill twice.

<details>
<summary><strong>Claude Code</strong></summary>

```bash
claude plugin marketplace add Reddirector/reddirectorskills
claude plugin install reddirector-skills@reddirector
```

Updates itself by default.

</details>

<details>
<summary><strong>Codex</strong></summary>

```bash
codex plugin marketplace add Reddirector/reddirectorskills
codex plugin add reddirector-skills@reddirector
```

Updates itself at startup.

</details>

<details>
<summary><strong>GitHub Copilot</strong> (CLI and VS Code)</summary>

```bash
copilot plugin marketplace add Reddirector/reddirectorskills
copilot plugin install reddirector-skills@reddirector
```

Then, once, add to `~/.copilot/settings.json`:

```json
{
  "extraKnownMarketplaces": {
    "reddirector": {
      "source": { "source": "github", "repo": "Reddirector/reddirectorskills" },
      "autoUpdate": true
    }
  }
}
```

In VS Code, run **Chat: Install Plugin From Source** and enter `https://github.com/Reddirector/reddirectorskills`.

</details>

<details>
<summary><strong>Gemini CLI</strong> (manual updates)</summary>

```bash
gemini skills install https://github.com/Reddirector/reddirectorskills.git --path skills/productivity
```

Re-run to update.

</details>

<details>
<summary><strong>Antigravity &amp; any other agent, or editable files</strong> (manual updates)</summary>

```bash
npx skills@latest add Reddirector/reddirectorskills -a <agent>  # antigravity, cursor, opencode, windsurf, amp; omit -a to choose
```

To update, run `npx skills@latest update`, and re-run `add` to pick up new skills.

</details>

## Why These Skills Exist

### #1: AI Shopping Answers Are Just Search Snippets

**The Problem**. Most AI shopping recommendations just summarize top search results or SEO affiliate blogs. Meanwhile, AI-generated fake products, hijacked listings, review bursts, and off-platform payment scams are rising — so users get burned.

**The Fix** is [`verified-product-finder`](./skills/productivity/verified-product-finder/SKILL.md):

- Opens real listings (including pasted Amazon, Flipkart, or other shopping URLs) on trusted marketplaces ([`marketplaces.md`](./skills/productivity/verified-product-finder/references/marketplaces.md)) instead of trusting search snippets.
- Tracks **latest buyers**, **purchase volume**, and **top helpful-voted reviews** (positive, negative, and mixed) with direct links.
- Runs parallel **Review Analysis**, **Seller Verification**, and **Price Sanity** checks ([`AGENTS.md`](./skills/productivity/verified-product-finder/AGENTS.md)), with a sequential single-agent fallback.
- Generates **buying-activity and price graphs** ([`graph_builder.py`](./skills/productivity/verified-product-finder/scripts/graph_builder.py)) and surfaces **cheaper well-reviewed alternatives**.
- Applies deterministic **Hard Reject**, **Flag**, and **Verdict Tier** rules ([`DECISIONS.md`](./skills/productivity/verified-product-finder/DECISIONS.md)) and scores listings with Python 3 stdlib scripts ([`trust_score.py`](./skills/productivity/verified-product-finder/scripts/trust_score.py), [`review_stats.py`](./skills/productivity/verified-product-finder/scripts/review_stats.py), [`price_sanity.py`](./skills/productivity/verified-product-finder/scripts/price_sanity.py)).
- Cross-verifies every benchmark and URL through a mandatory **Judge Verifier sub-agent** ([`judge-verifier-agent.md`](./skills/productivity/verified-product-finder/agents/judge-verifier-agent.md)) before delivering the report, and reports `"Could not verify"` honestly whenever data is missing.

## Reference

Skills split on one axis: who can invoke them. **Model-invoked** skills can be invoked by you *or* reached for automatically by the agent when the task fits; they hold the reusable discipline. **User-invoked** skills (`disable-model-invocation: true`) fire only when you invoke them directly.

### Productivity

General-purpose, evidence-first workflows.

**Model-invoked**

- **[verified-product-finder](./skills/productivity/verified-product-finder/SKILL.md)**: Verifies physical products before recommending them by inspecting real marketplace listings, buyer reviews, seller credibility, and price sanity. Works across Amazon.in, Flipkart, Croma, Reliance Digital, official brand stores, and global marketplaces.
