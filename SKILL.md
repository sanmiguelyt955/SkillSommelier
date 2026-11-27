---
name: skillsommelier
description: Find the best Agent Skills (SKILL.md) for any need, in any language, with a security review of each one, real requirements (paid keys, heavy models, OS), fake-install detection and your own skills first. Use when the user asks for a skill to do something, wants to know if a skill is safe, or before installing a skill.
---

# SkillSommelier

1. Run `python3 skillsommelier.py "<need>" --where cloud --json` (or without `--json` for a table).
2. Recommend only skills from `results` (and `needs_extra` if the user accepts the extra). Never recommend `dangerous`.
3. Before installing one, run `python3 skillsommelier.py --audit owner/repo/skill` and read its SKILL.md yourself.
4. If `results` is empty, show `family` (connectors and repos from the sibling finders).
