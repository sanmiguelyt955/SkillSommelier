# SkillSommelier 🍷

**The smart Agent-Skill finder.** Tell it what you want to do, in any language, and it pours you the best
[Agent Skills](https://docs.claude.com/en/docs/agents-and-tools/agent-skills) (folders with a `SKILL.md`, for Claude Code, Codex, Cursor, Gemini CLI…),
best first — and it **reads every skill before recommending it**.

Sibling of [RepoSommelier](https://github.com/sanmiguelyt955/RepoSommelier) (repos) and [MCPSommelier](https://github.com/sanmiguelyt955/MCPSommelier) (connectors).

```bash
python3 skillsommelier.py "make launch videos with music synced to the beat"
python3 skillsommelier.py "humanizar textos" --where cloud
python3 skillsommelier.py --audit heygen-com/hyperframes/hyperframes   # security review of one skill
python3 skillsommelier.py "..." --json                                 # for agents
```

## What makes it different
1. **Security review of every skill.** A skill is text your agent obeys, so a bad one can make it misbehave. SkillSommelier reads the `SKILL.md` and the scripts it points to:
   - ⛔ **dangerous** (never recommended): sends keys/env/SSH files somewhere, pipes a download into a shell, decodes hidden code, wipes files, tells the agent to hide things or skip permissions, hidden unicode, or is built to dodge anti-bot/captcha protections.
   - ⚠️ **review**: phones home (telemetry), sudo, edits your shell profile, runs remote code at install time.
2. **Real requirements only.** A skill itself is free and needs no GPU — but what it tells the agent to use might. It flags 💳 paid API keys, 🧱 heavy models/GPU, 🍎 macOS-only, 🪟 Windows-only **only when the SKILL.md really asks for it**. Like its siblings, those go to their own section **without losing points**, and what does not work where you are (`--where cloud`) goes to another.
3. **Fake installs.** Millions of installs on a repo with a few dozen stars, or the same skill copied under many accounts → ⚠️.
4. **Your skills first.** It reads `~/.claude/skills`, `./.claude/skills`, `--skills-dir` and `data/inventory.json`.
5. **Many sources.** [skills.sh](https://skills.sh) (installs), [SkillsMP](https://skillsmp.com) (GitHub stars), GitHub code search (`filename:SKILL.md`), the official `anthropics/skills`, Hacker News, and YouTube (`--youtube`, through Firecrawl).
6. **Family.** If no skill fits, it asks MCPSommelier and RepoSommelier (when they sit in sibling folders).

## Score (0-100)
relevance 35 · judge 20 (Gemini, optional; `GEMINI_API_KEY`) · you have it 15 · trust 15 (official vendor or stars; fake installs cut it) · safety 15.

`--verdict owner/repo/skill good|bad "note"` teaches it what worked for you.

Read-only: it never installs or runs what it finds. Install the one you choose with the command it prints (`npx skills add owner/repo --skill name`).

MIT License.

## 🧰 Kit for a goal (the three finders together)
`kit.py` (same file in RepoSommelier, MCPSommelier and SkillSommelier) turns a goal into a complete kit:
it splits the goal into steps and, for each step, gives **only what it needs**: 📦 repo, 🔌 connector, 🎓 skill —
or 🤖 nothing when the AI does it alone. It respects your conditions: **free** (paid things go to an optional line) and
**to monetize** (non-commercial licenses are flagged ⛔).
```bash
python3 kit.py "I want to make animated videos for free with AI and publish them on YouTube to monetize them" --where cloud
```
Needs the three repos side by side (../reposommelier, ../mcpsommelier, ../skillsommelier).

## bottleneck.py — find your bottleneck and the kit that fixes it

The three finders do not only search when you ask: `bottleneck.py` reads what you say, your notes/logs and the finders' own history, finds what slows you down or blocks you (quotas, platform blocks, manual work, waiting, disk/GPU, logins, not always-on, coordination, bad results, cost), ranks it and builds the kit that fixes each one with `kit.py`.

```
python3 bottleneck.py "Gemini gives me 429, every video I download by hand"      # what you say
python3 bottleneck.py --notes ~/notes ~/project/docs                              # it finds it in your notes
python3 bottleneck.py "..." --run 2 --no-gemini                                   # also build the kit for the top 2
```

A note line only counts if it also says something went wrong (a note that just describes something is not your bottleneck); what you say weighs 5×. For platform blocks it only looks for official or authorized routes — it never searches for ways to dodge a block. Read-only: it never installs or runs what it finds.

## solutions.py — several excellent ways to solve your problem

```
python3 solutions.py "YouTube blocks downloads from the cloud"
python3 solutions.py "..." --no n8n paid        # "I don't want n8n / nothing paid": out, the next one at the same level comes in
python3 solutions.py "..." --more               # more options; it remembers what it already showed you
python3 solutions.py --bottleneck 1 --notes ~/notes
```

It attacks the problem from different paths (a connector, your own repo, a skill, automating it, an alternative tool, an MCP server, a CLI, a library, and what fixes that kind of bottleneck), keeps the best tool of each path that works, and ranks the options best → least good — but only options close to the best one pass (`--gap`, default 20 points): it does not lower the bar to fill the list. When options run out it never says "there are no more": it searches again with new words and other angles, and always offers `--more`. Leaked material, cracks and jailbreaks are never recommended; for platform blocks only official or authorized routes.

**Two phases (agent review), like kit.py:** `solutions.py "..." --save cand.json` searches, checks and saves every candidate and prints a review sheet; then your AI agent decides: `solutions.py --from cand.json --review '{"order": [...], "drop": [...], "why": {...}, "add": [...]}'`. Found-and-verified options are marked 🔎, ideas added by the agent 🧠.

## improve.py — recommendations you did not ask for

`python3 improve.py [--notes ...] [--top 3] [--no-check]` reads your notes and the finders' history and tells you, without being asked: what was left pending «the other day» and how to pick it up, which of the tools you use were abandoned (with the command for an alternative), problems in your notes «just in case», old searches that may have something better now, and **ideas out of nothing**: repos born this week on your topics (skipping fast-growing ones with no license and Windows-only apps) and combinations of two of your own tools.

## apis.py (4th finder) and reverse.py (clean reverse engineering)

- `apis.py "need"` — free public APIs from public-apis (~2,500), no-key first; kit.py, solutions.py and bottleneck.py now use it as the kind 🌐 `api`.
- `reverse.py <repo | owner/repo/skill | url | name>` — reads the public material, adds «build your own X» tutorials and free APIs, and writes a sheet with the AI fallback: what it does, how it works, what makes it good, how WE would build our own with our tools, and its limits (license, never copy closed code). Saved in `../Claude/docs/reversa/`.
- `improve.py` now also reads `../Claude/registros/errores.jsonl` (herramientas/bitacora.py) and recommends fixing at the root the errors that repeat.
