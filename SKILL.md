---
name: skillsommelier
description: Find the best Agent Skills (SKILL.md) for any need, in any language, with a security review of each one, real requirements (paid keys, heavy models, OS), fake-install detection and your own skills first. Use when the user asks for a skill to do something, wants to know if a skill is safe, or before installing a skill.
---

# SkillSommelier

1. Run `python3 skillsommelier.py "<need>" --where cloud --json` (or without `--json` for a table).
2. Recommend only skills from `results` (and `needs_extra` if the user accepts the extra). Never recommend `dangerous`.
3. Before installing one, run `python3 skillsommelier.py --audit owner/repo/skill` and read its SKILL.md yourself.
4. If `results` is empty, show `family` (connectors and repos from the sibling finders).

## Complete kit for a goal (kit.py) — review it yourself, no Gemini needed
1. Write the plan yourself (steps; for each one only the kinds it really needs: repo, connector, skill, or none):
   `python3 kit.py "<goal>" --where cloud --plan '{"free": true, "commercial": true, "steps": [{"step": "...", "query": "english words", "kinds": ["repo"], "why": "..."}]}' --save cand.json`
2. Read the REVIEW SHEET it prints (only verified, condition-filtered options). For each step pick the option that REALLY
   serves that step of the goal, or null (e.g. a transcript tool does not upload videos).
3. `python3 kit.py --from cand.json --review '{"steps": [{"step": 1, "repo": "owner/name", "connector": null, "skill": null, "why": "..."}]}'`
   → the final kit: 🥇 best combination per step, then one table for repos, one for skills, one for connectors.
