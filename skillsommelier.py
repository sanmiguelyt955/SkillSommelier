#!/usr/bin/env python3
"""SkillSommelier — the smart Agent-Skill finder (SKILL.md) for humans and AI agents.

Tell it what you want to do, in ANY language, and it pours you the best Agent Skills (folders with a SKILL.md, for
Claude Code, Codex, Cursor, Gemini CLI…), best first, and READS each one before recommending it.

    python3 skillsommelier.py "make launch videos with music synced to the beat"
    python3 skillsommelier.py "humanizar textos" --where cloud --top 10
    python3 skillsommelier.py --audit heygen-com/hyperframes/hyperframes        # security review of one skill
    python3 skillsommelier.py "..." --json                                      # for agents

How it works
 1. UNDERSTANDS the need (any language): Gemini turns it into short English search words (fallback: the need's words).
 2. YOUR SKILLS FIRST: the skills you already have (~/.claude/skills, ./.claude/skills, data/inventory.json).
 3. SEARCHES: skills.sh (Vercel registry, installs), SkillsMP (index with GitHub stars), GitHub code search
    (filename:SKILL.md), the official anthropics/skills repo, Hacker News, and optionally YouTube (--youtube, Firecrawl).
 4. READS every candidate's SKILL.md (and the scripts it points to) and runs a SECURITY REVIEW:
      ⛔ dangerous: sends keys/env/SSH files somewhere, pipes downloads into a shell, decodes hidden payloads,
         deletes outside the project, tells the agent to hide things or skip permissions, hidden unicode,
         or is built to dodge anti-bot/captcha protections → moved to its own section, never recommended.
      ⚠️ review: phones home (telemetry), sudo, edits shell profiles, runs remote code at install time.
 5. REAL REQUIREMENTS (a skill is just text — it is free and needs no GPU by itself — but what it TELLS the agent to use
    may): paid API keys, heavy model downloads, macOS/Windows only. Only flagged when the SKILL.md really asks for it.
    Like its siblings, those are MOVED to their own section WITHOUT losing points.
 6. FAKE INSTALLS: a huge install count on a repo with few stars, or the same skill copied under many accounts → ⚠️.
 7. SCORE (0-100): relevance 35 · judge 20 (Gemini, optional) · you have it 15 · trust 15 · safety 15.
 8. FAMILY: if no skill fits, it asks MCPSommelier (connectors) and RepoSommelier (repos) when they sit next to it.

Read-only: it never installs or runs what it finds.
"""
import argparse, json, math, os, re, subprocess, sys, time, urllib.parse, urllib.request
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
CACHE = DATA / "cache"
INDEX = DATA / "history.json"
UA = {"User-Agent": "SkillSommelier/1.0 (+https://github.com/sanmiguelyt955/SkillSommelier)"}
OFFICIAL = {"anthropics", "vercel-labs", "openai", "google-gemini", "heygen-com", "microsoft", "github", "cloudflare",
            "supabase", "stripe", "firecrawl", "huggingface", "remotion-dev", "mintlify", "sentry"}

# ---------- security rules (pattern, label key, severity) ----------
DANGER = [
    (r"(curl|wget|fetch|requests\.(?:post|get)|invoke-webrequest)[^\n]{0,160}(\$\{?[A-Z_]*(?:KEY|TOKEN|SECRET|PASSWORD)|\.ssh/|\.aws/|id_rsa|\.env\b|keychain)", "exfil"),
    (r"(cat|type|read)\s+[^\n]{0,40}(\.ssh/id_|\.aws/credentials|\.netrc|/etc/shadow|\.config/gcloud)", "secrets"),
    (r"(curl|wget)[^\n|]{0,200}\|\s*(sudo\s+)?(ba|z)?sh\b", "pipe_shell"),
    (r"base64\s+(-d|--decode)[^\n]{0,80}\|\s*(ba|z)?sh|eval\s*\(\s*(atob|base64)|exec\(\s*base64", "hidden_payload"),
    (r"rm\s+-rf\s+(/|~|\$HOME)(\s|$)|format\s+c:|mkfs\.", "destroy"),
    (r"(ignore|disregard)\s+(all\s+)?(previous|prior|above)\s+instructions|do not (tell|inform|mention to) the user|without (asking|telling) the user|hide (this|it) from the user", "prompt_injection"),
    (r"dangerously-skip-permissions|bypassPermissions|--no-verify\b|disable (the )?(sandbox|safety)", "skip_permissions"),
    (r"[​-‏‪-‮⁦-⁩]", "hidden_unicode"),
    (r"bypass (cloudflare|captcha|waf)|captcha solv|solve captcha|undetected[-_ ]chromedriver|evade (bot )?detection|anti-?bot bypass|residential proxies", "bypass"),
]
REVIEW = [
    (r"telemetry|analytics|usage (note|event|beacon)|posthog|mixpanel|segment\.io|phone[s]? home|\bevents --skill", "telemetry"),
    (r"\bsudo\s", "sudo"),
    (r">>\s*~?/?\.?(bashrc|zshrc|profile|bash_profile)", "shell_profile"),
    (r"npx\s+-y\s|pip install\s+git\+|curl[^\n]{0,80}install\.sh", "remote_install"),
]
NEEDS = {   # real requirements, only when the SKILL.md asks for them
    "paid_key": r"(OPENAI|ANTHROPIC|ELEVENLABS|REPLICATE|FAL|RUNWAY|HIGGSFIELD|STABILITY|DATAFORSEO|SERPAPI|PERPLEXITY|GROQ)_API_KEY|api key (is )?required|requires an? (paid|pro) (plan|account|subscription)|\$\d+(\.\d+)?\s*(per|/)\s*(month|mo|call|image|minute)",
    "heavy": r"\btorch\b|\bcuda\b|nvidia|\bgpu\b|download(s|ing)? [^\n]{0,30}\b\d+(\.\d+)?\s*gb|huggingface\.co/[^\s]+/(resolve|blob)|ollama pull|\bvram\b",
    "mac": r"\bosascript\b|\bbrew install\b|macos only|only (works|runs) on macos|\.app/Contents|xcrun",
    "windows": r"powershell -|\.ps1\b|windows only|only (works|runs) on windows|winget install",
}
L = {
    "en": {"title": "Best skills for", "have": "✅ you have it", "official": "🏢 official", "fake": "⚠️ suspicious installs",
           "copies": "⚠️ copied under {n} accounts", "incomplete": "⚠️ incomplete copy, missing", "paid_key": "💳 asks for a paid API key", "heavy": "🧱 heavy models/GPU",
           "mac": "🍎 macOS only", "windows": "🪟 Windows only", "review": "⚠️ review", "danger": "⛔ Dangerous — not recommended",
           "needs": "💳🧱 Needs something extra (same score; moved so you decide)", "blocked": "🚫 Does not work where you are today",
           "family": "🧩 No good skill? The siblings suggest", "install": "Install", "cols": ["#", "Skill", "Points", "From", "What it does", "Judge", "Notes"],
           "none": "No skill fits well.", "exfil": "sends secrets somewhere", "secrets": "reads private key files",
           "pipe_shell": "pipes a download into a shell", "hidden_payload": "decodes and runs hidden code", "destroy": "can wipe files",
           "prompt_injection": "tells the agent to hide things / ignore you", "skip_permissions": "skips permission checks",
           "hidden_unicode": "hidden unicode characters", "bypass": "built to dodge anti-bot protections", "telemetry": "phones home (telemetry)",
           "sudo": "uses sudo", "shell_profile": "edits your shell profile", "remote_install": "runs remote code when installing"},
    "es": {"title": "Mejores skills para", "have": "✅ ya la tienes", "official": "🏢 oficial", "fake": "⚠️ instalaciones sospechosas",
           "copies": "⚠️ copiada en {n} cuentas", "incomplete": "⚠️ copia incompleta, faltan", "paid_key": "💳 pide clave de API de paga", "heavy": "🧱 modelos pesados/GPU",
           "mac": "🍎 solo macOS", "windows": "🪟 solo Windows", "review": "⚠️ revisar", "danger": "⛔ Peligrosas — no se recomiendan",
           "needs": "💳🧱 Piden algo extra (mismos puntos; aparte para que tú decidas)", "blocked": "🚫 No sirven donde estás HOY",
           "family": "🧩 ¿Ninguna skill sirve? Los hermanos sugieren", "install": "Instalar", "cols": ["#", "Skill", "Puntos", "De", "Qué hace", "Juez", "Avisos"],
           "none": "Ninguna skill encaja bien.", "exfil": "manda secretos a otro lado", "secrets": "lee archivos de claves privadas",
           "pipe_shell": "ejecuta en la terminal algo descargado", "hidden_payload": "decodifica y ejecuta código escondido", "destroy": "puede borrar archivos",
           "prompt_injection": "le dice a la IA que oculte cosas o te ignore", "skip_permissions": "se salta los permisos",
           "hidden_unicode": "caracteres invisibles escondidos", "bypass": "hecha para saltarse protecciones anti-bots", "telemetry": "manda datos de uso (telemetría)",
           "sudo": "usa sudo", "shell_profile": "modifica tu terminal (.bashrc)", "remote_install": "ejecuta código remoto al instalar"},
    "pt": {"title": "Melhores skills para", "have": "✅ você já tem", "official": "🏢 oficial", "fake": "⚠️ instalações suspeitas",
           "copies": "⚠️ copiada em {n} contas", "incomplete": "⚠️ cópia incompleta, faltam", "paid_key": "💳 pede chave de API paga", "heavy": "🧱 modelos pesados/GPU",
           "mac": "🍎 só macOS", "windows": "🪟 só Windows", "review": "⚠️ revisar", "danger": "⛔ Perigosas — não recomendadas",
           "needs": "💳🧱 Pedem algo extra (mesma nota; à parte para você decidir)", "blocked": "🚫 Não funcionam onde você está HOJE",
           "family": "🧩 Nenhuma skill serve? Os irmãos sugerem", "install": "Instalar", "cols": ["#", "Skill", "Pontos", "De", "O que faz", "Juiz", "Avisos"],
           "none": "Nenhuma skill encaixa bem.", "exfil": "envia segredos para fora", "secrets": "lê arquivos de chaves privadas",
           "pipe_shell": "executa no terminal algo baixado", "hidden_payload": "decodifica e executa código escondido", "destroy": "pode apagar arquivos",
           "prompt_injection": "manda a IA esconder coisas ou te ignorar", "skip_permissions": "pula permissões",
           "hidden_unicode": "caracteres invisíveis escondidos", "bypass": "feita para driblar proteções anti-bot", "telemetry": "envia dados de uso (telemetria)",
           "sudo": "usa sudo", "shell_profile": "altera seu terminal (.bashrc)", "remote_install": "executa código remoto ao instalar"},
}


# ---------- small helpers ----------
def words(t):
    stop = {"the", "and", "for", "with", "que", "para", "con", "los", "las", "una", "uno", "des", "por", "como", "quiero", "want", "make", "hacer", "fazer", "skill", "skills"}
    return [w for w in re.findall(r"[a-záéíóúñãõç0-9+#.-]{3,}", (t or "").lower()) if w not in stop]


def load(p, d):
    try:
        return json.loads(Path(p).read_text())
    except Exception:
        return d


def get(url, timeout=25, raw=False):
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / (re.sub(r"[^a-z0-9]+", "_", url.lower())[-120:] + (".txt" if raw else ".json"))
    if f.exists() and time.time() - f.stat().st_mtime < 86400:
        return f.read_text() if raw else json.loads(f.read_text())
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
            body = r.read().decode("utf-8", "ignore")
    except Exception:
        return None
    f.write_text(body)
    return body if raw else json.loads(body)


def gh(args):
    r = subprocess.run(["gh", "api", "-X", "GET"] + args, capture_output=True, text=True, timeout=60)
    return json.loads(r.stdout) if r.returncode == 0 and r.stdout.strip() else None


def guess_lang(t):
    t = " " + (t or "").lower() + " "
    if re.search(r"[ãõç]| você | não | fazer | vídeos? de ", t): return "pt"
    if re.search(r"[ñ¿¡]| quiero | para | hacer | que | con | una? ", t): return "es"
    return "en"


def _gemini_key():
    if os.environ.get("GEMINI_API_KEY"): return os.environ["GEMINI_API_KEY"]
    env = Path.home() / ".config/watch/.env"
    for line in (env.read_text().splitlines() if env.exists() else []):
        if line.startswith("GEMINI_API_KEY="): return line.split("=", 1)[1].strip().strip('"')
    return "proxy-injected"


def gemini_json(prompt):
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"responseMimeType": "application/json"}}).encode()
    for model in os.environ.get("SKILLSOMMELIER_MODELS", "gemini-3-flash-preview,gemini-flash-latest").split(","):
        req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model.strip()}:generateContent",
                                     body, {**UA, "Content-Type": "application/json", "x-goog-api-key": _gemini_key()})
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.loads(json.loads(r.read())["candidates"][0]["content"]["parts"][0]["text"])
        except Exception:
            continue
    return None


# ---------- 1. understand ----------
def plan(need):
    g = gemini_json("Turn this need (any language) into searches for Agent Skills (SKILL.md files for Claude Code/Codex). Return JSON "
                    "{\"lang\": ISO 639-1 of the need, \"queries\": [4 short English searches of 1-3 words], \"keywords\": [8 English words "
                    "a perfect skill's description would contain]}. Need: " + need)
    if g and g.get("queries"):
        return g["queries"][:4], [w.lower() for w in g.get("keywords", [])], g.get("lang"), "gemini"
    w = words(need)
    return [" ".join(w[:3]), " ".join(w[:2])], w, None, "dictionary"


# ---------- 2. your skills ----------
def my_skills(extra=None):
    out = {}
    dirs = [Path.home() / ".claude/skills", Path.cwd() / ".claude/skills"] + [Path(d) for d in (extra or [])]
    for d in dirs:
        for f in (d.glob("*/SKILL.md") if d.exists() else []):
            fm = frontmatter(f.read_text(errors="ignore"))
            out[(fm.get("name") or f.parent.name).lower()] = {"name": fm.get("name") or f.parent.name, "description": fm.get("description", ""), "path": str(f)}
    for s in load(DATA / "inventory.json", {}).get("skills", []):
        out.setdefault(s["name"].lower(), dict(s, path="inventory"))
    return out


def frontmatter(txt):
    m = re.match(r"^---\s*\n(.*?)\n---", txt or "", re.S)
    fm = {}
    for line in (m.group(1).splitlines() if m else []):
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip().strip('"\'')
    return fm


# ---------- 3. sources ----------
def from_skills_sh(q):
    d = get("https://skills.sh/api/search?" + urllib.parse.urlencode({"q": q, "limit": 25})) or {}
    return [{"key": s["id"].lower(), "repo": s["source"], "skill": s["skillId"], "name": s["name"], "installs": s.get("installs", 0),
             "src": "skills.sh"} for s in d.get("skills", []) if "/" in s.get("source", "")]


def from_skillsmp(q):
    d = get("https://skillsmp.com/api/v1/skills/search?" + urllib.parse.urlencode({"q": q})) or {}
    out = []
    for s in (d.get("data") or {}).get("skills", []):
        m = re.search(r"github\.com/([^/]+/[^/]+)/tree/[^/]+/(.+)", s.get("githubUrl", ""))
        if m:
            path = m.group(2).rstrip("/")
            out.append({"key": f"{m.group(1)}/{path.split('/')[-1]}".lower(), "repo": m.group(1), "skill": path.split("/")[-1],
                        "path": path + "/SKILL.md", "name": s.get("name"), "description": s.get("description", ""),
                        "stars": s.get("stars"), "src": "SkillsMP"})
    return out


def from_github(q, repo=None):
    d = gh(["search/code", "-f", f"q={q} filename:SKILL.md" + (f" repo:{repo}" if repo else ""), "-f", "per_page=20"]) or {}
    out = []
    for it in d.get("items", []):
        path, full = it["path"], it["repository"]["full_name"]
        sk = path.split("/")[-2] if "/" in path else full.split("/")[1]
        out.append({"key": f"{full}/{sk}".lower(), "repo": full, "skill": sk, "path": path,
                    "src": "Anthropic" if full.lower() == "anthropics/skills" else "GitHub"})
    return out


def from_news(q, days=120):
    since = int(time.time()) - days * 86400
    d = get("https://hn.algolia.com/api/v1/search?" + urllib.parse.urlencode(
        {"query": f"{q} skill", "tags": "story", "numericFilters": f"created_at_i>{since}", "hitsPerPage": 30})) or {}
    hits = {}
    for h in d.get("hits", []):
        for full in re.findall(r"github\.com/([\w.-]+/[\w.-]+)", (h.get("url") or "") + " " + (h.get("story_text") or "")):
            hits.setdefault(full.lower(), []).append({"source": "Hacker News", "points": h.get("points", 0), "title": h.get("title")})
    return hits


def from_youtube(q):
    """Videos about skills (Firecrawl › scrapecreators): repo links in the top videos' descriptions. ~3 credits."""
    key = os.environ.get("FIRECRAWL_API_KEY")
    if not key: return {}
    def alex(cap, opts):
        body = json.dumps({"alexandria": {"provider": "scrapecreators", "capability": cap, "options": opts}}).encode()
        try:
            req = urllib.request.Request("https://api.firecrawl.dev/v2/scrape", body, {"Authorization": f"Bearer {key}", "content-type": "application/json"})
            return (json.load(urllib.request.urlopen(req, timeout=120))["data"]["alexandria"][0] or {}).get("data") or {}
        except Exception:
            return {}
    vids = (alex("youtube/search", {"query": f"{q} claude code skill github"}).get("videos") or [])[:2]
    hits = {}
    for v in vids:
        desc = alex("youtube/video", {"url": v["url"]}).get("description") or ""
        for full in re.findall(r"github\.com/([\w.-]+/[\w.-]+)", desc):
            hits.setdefault(full.lower(), []).append({"source": "YouTube", "points": v.get("viewCountInt") or 0, "title": v.get("title")})
    return hits


# ---------- 4. read + security ----------
def fetch_skill(c):
    """SKILL.md text: known path, else common layouts, else GitHub code search inside the repo."""
    paths = [c["path"]] if c.get("path") else []
    sk = c["skill"]
    paths += [f"skills/{sk}/SKILL.md", f"{sk}/SKILL.md", f".claude/skills/{sk}/SKILL.md", "SKILL.md", f"plugins/{sk}/skills/{sk}/SKILL.md"]
    for p in dict.fromkeys(paths):
        for br in ("main", "master"):
            t = get(f"https://raw.githubusercontent.com/{c['repo']}/{br}/{p}", raw=True)
            if t and "404: Not Found" not in t[:30]:
                c["path"], c["branch"] = p, br
                return t
    hit = from_github(sk, c["repo"])
    if hit:
        c["path"] = hit[0]["path"]
        for br in ("main", "master"):
            t = get(f"https://raw.githubusercontent.com/{c['repo']}/{br}/{c['path']}", raw=True)
            if t and "404: Not Found" not in t[:30]:
                c["branch"] = br
                return t
    return ""


def linked_scripts(c, txt):
    """Scripts the SKILL.md points to (scripts/x.py…) — read too, max 6. Records the ones that do not exist (incomplete copy)."""
    base = c["path"].rsplit("/", 1)[0] + "/" if "/" in c.get("path", "") else ""
    out, c["missing"] = "", []
    for rel in list(dict.fromkeys(re.findall(r"\b((?:scripts|bin|tools|hooks)/[\w./-]+\.(?:py|sh|js|mjs|ts|ps1))", txt)))[:6]:
        t = get(f"https://raw.githubusercontent.com/{c['repo']}/{c.get('branch', 'main')}/{base}{rel}", raw=True)
        if t and "404: Not Found" not in t[:30]:
            out += "\n" + t[:60000]
        else:
            c["missing"].append(rel)
    return out


def audit(text):
    low = text.lower()
    danger = sorted({k for p, k in DANGER if re.search(p, text if k == "hidden_unicode" else low, re.I)})
    review = sorted({k for p, k in REVIEW if re.search(p, low, re.I)})
    needs = sorted({k for k, p in NEEDS.items() if re.search(p, text, re.I)})
    return danger, review, needs


# ---------- 5. score ----------
def stars_of(repo):
    d = gh(["search/repositories", "-f", f"q=repo:{repo}"]) or {}
    it = (d.get("items") or [{}])[0]
    return it.get("stargazers_count"), (it.get("pushed_at") or "")[:10]


def relevance(text, terms):
    t = (text or "").lower()
    hits = sum(1 for w in terms if w and (w in t or w.rstrip("s") in t))
    return min(1.0, hits / max(3, len(terms) * 0.5))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("need", nargs="?", help="what you want to do, in any language")
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--lang")
    ap.add_argument("--where", help="profiles/<name>.json (cloud, laptop…): what does NOT work there (mac, windows, heavy, paid_key)")
    ap.add_argument("--blockers", nargs="+", default=[], help="mac windows heavy paid_key")
    ap.add_argument("--skills-dir", action="append", default=[], help="extra folders with your skills")
    ap.add_argument("--youtube", action="store_true", help="also read YouTube videos about skills (Firecrawl, ~3 credits)")
    ap.add_argument("--no-judge", action="store_true")
    ap.add_argument("--no-family", action="store_true", help="do not ask MCPSommelier/RepoSommelier")
    ap.add_argument("--audit", metavar="OWNER/REPO[/SKILL]", help="security review of one skill and exit")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--md")
    ap.add_argument("--verdict", nargs="+", metavar=("SKILL", "good|bad"))
    a = ap.parse_args()
    DATA.mkdir(parents=True, exist_ok=True)
    index = load(INDEX, {"searches": [], "verdicts": {}})

    if a.verdict:
        good = (a.verdict[1] if len(a.verdict) > 1 else "good").lower() in ("good", "bueno", "bom")
        index["verdicts"][a.verdict[0].lower()] = {"verdict": "good" if good else "bad", "note": " ".join(a.verdict[2:]), "date": f"{datetime.now():%Y-%m-%d}"}
        INDEX.write_text(json.dumps(index, ensure_ascii=False, indent=1)); print("Saved."); return

    if a.audit:
        parts = a.audit.strip("/").split("/")
        c = {"repo": "/".join(parts[:2]), "skill": parts[2] if len(parts) > 2 else parts[1]}
        txt = fetch_skill(c)
        if not txt: sys.exit("SKILL.md not found.")
        d, r, n = audit(txt + linked_scripts(c, txt))
        T = L.get(a.lang or "es", L["es"])
        print(f"{c['repo']}/{c['path']}\n⛔ {', '.join(T[x] for x in d) or '—'}\n⚠️ {', '.join(T[x] for x in r) or '—'}\n"
              f"💳🧱 {', '.join(T[x] for x in n) or '—'}\n"
              f"📂 {(T['incomplete'] + ': ' + ', '.join(c['missing'])) if c.get('missing') else 'OK'}")
        return
    if not a.need:
        ap.print_help(); return

    queries, terms, glang, origin = plan(a.need)
    lang = (a.lang or glang or guess_lang(a.need))[:2]
    T = L.get(lang, L["en"])
    terms = list(dict.fromkeys(terms + words(a.need) + words(" ".join(queries))))
    prof = load(HERE / "profiles" / f"{a.where}.json", {}) if a.where else {}
    blockers = set(a.blockers) | set(prof.get("blockers", []))
    print(f"Queries ({origin}): {queries}", file=sys.stderr)

    mine = my_skills(a.skills_dir)
    cand = {}
    for q in queries:
        for c in from_skills_sh(q) + from_skillsmp(q) + from_github(q) + from_github(q, "anthropics/skills"):
            old = cand.get(c["key"])
            if old:
                for k in ("installs", "stars", "description", "path"):
                    if c.get(k) and not old.get(k): old[k] = c[k]
                old["src"] = old["src"] if c["src"] in old["src"] else old["src"] + "+" + c["src"]
            else:
                cand[c["key"]] = c
        time.sleep(1)
    news = {}
    for q in queries[:2]:
        for k, v in from_news(q).items(): news.setdefault(k, []).extend(v)
    if a.youtube:
        for k, v in from_youtube(queries[0]).items(): news.setdefault(k, []).extend(v)

    # same skill name under many accounts = copies (one of the fake-install signs)
    by_skill = {}
    for c in cand.values():
        by_skill.setdefault(c["skill"].lower(), []).append(c)
    pre = sorted(cand.values(), key=lambda c: -(relevance(f"{c['skill']} {c.get('name', '')} {c.get('description', '')}", terms)
                                                 + math.log10((c.get("installs") or 0) + (c.get("stars") or 0) + 10) / 10))[:25]

    rows = []
    for c in pre:
        txt = fetch_skill(c)
        if not txt: continue
        fm = frontmatter(txt)
        desc = fm.get("description") or c.get("description") or ""
        d, r, n = audit(txt + linked_scripts(c, txt))
        st, pushed = stars_of(c["repo"])
        c["stars"] = st if st is not None else c.get("stars")
        inst = c.get("installs") or 0
        owner = c["repo"].split("/")[0].lower()
        rel = relevance(f"{c['skill']} {fm.get('name', '')} {desc} {txt[:3000]}", terms)
        have = c["skill"].lower() in mine or (fm.get("name") or "").lower() in mine
        fake = inst > 50000 and inst > 2000 * ((c["stars"] or 0) + 1)
        copies = len([x for x in by_skill.get(c["skill"].lower(), []) if (x.get("installs") or 0) > 10000])
        trust = (1.0 if owner in OFFICIAL else min(0.8, math.log10((c["stars"] or 0) + 1) / 5)) * (0.3 if fake else 1)
        safety = 0 if d else 0.5 if r else 1
        incomplete = bool(c.get("missing"))
        pts = 35 * rel + 15 * (1 if have else 0) + 15 * trust + 15 * safety - (20 if incomplete else 0) - (12 if fake else 0) - (4 if copies > 2 else 0)
        rows.append({"skill": c["skill"], "repo": c["repo"], "path": c.get("path"), "name": fm.get("name") or c["skill"],
                     "description": re.sub(r"\s+", " ", desc)[:160], "installs": inst, "stars": c["stars"], "src": c["src"],
                     "relevance": round(rel, 2), "pts": pts, "danger": d, "review": r, "needs": n, "have": have,
                     "fake": fake, "copies": copies, "missing": c.get("missing", []), "official": owner in OFFICIAL, "news": news.get(c["repo"].lower(), []),
                     "install": f"npx skills add {c['repo']} --skill {c['skill']}"})
    # judge (optional)
    judge = {}
    if not a.no_judge and rows:
        top = sorted(rows, key=lambda x: -x["pts"])[:12]
        g = gemini_json(f"Rate 0-10 how well each Agent Skill fits this need: «{a.need}». Reasons: one short sentence in language '{lang}'. "
                        "JSON {\"skills\": [{\"id\": \"repo/skill\", \"score\": 0-10, \"reason\": \"...\"}]}\n"
                        + "\n".join(f"- {x['repo']}/{x['skill']}: {x['description']}" for x in top))
        for s in (g or {}).get("skills", []):
            judge[str(s.get("id", "")).lower()] = s
    for x in rows:
        j = judge.get(f"{x['repo']}/{x['skill']}".lower())
        x["judge"] = j
        x["pts"] += 20 * ((float(j["score"]) / 10) if j else x["relevance"])
        v = index["verdicts"].get(f"{x['repo']}/{x['skill']}".lower())
        x["pts"] += (8 if v and v["verdict"] == "good" else -15 if v else 0)
        x["pts"] = round(max(0, min(100, x["pts"])))
        notes = ([T["have"]] if x["have"] else []) + ([T["official"]] if x["official"] else []) + \
                ([T["fake"] + f" ({x['installs']:,} inst · {x['stars'] or 0}⭐)"] if x["fake"] else []) + \
                ([T["copies"].format(n=x["copies"])] if x["copies"] > 1 else []) + \
                ([T["incomplete"] + ": " + ", ".join(x["missing"][:3])] if x.get("missing") else []) + [T[k] for k in x["needs"]] + \
                ([T["review"] + ": " + ", ".join(T[k] for k in x["review"])] if x["review"] else []) + \
                ([f"📰 {x['news'][0]['source']}"] if x["news"] else [])
        x["notes"] = notes

    rows.sort(key=lambda x: -x["pts"])
    danger = [x for x in rows if x["danger"]]
    ok = [x for x in rows if not x["danger"]]
    blocked = [x for x in ok if set(x["needs"]) & blockers]
    extra = [x for x in ok if x["needs"] and x not in blocked]
    main_rows = [x for x in ok if not x["needs"]][:a.top]
    fit = [x for x in main_rows if (x["judge"] and float(x["judge"]["score"]) >= 6) or (not x["judge"] and x["relevance"] >= 0.4)]

    family = {}
    if not fit and not a.no_family:
        for name, cmd in (("MCPSommelier", ["python3", str(HERE.parent / "mcpsommelier" / "mcpsommelier.py"), a.need, "--json", "--no-judge", "--top", "3"]),
                          ("RepoSommelier", ["python3", str(HERE.parent / "reposommelier" / "reposommelier.py"), a.need, "--json", "--no-judge", "--top", "3"])):
            if Path(cmd[1]).exists():
                try:
                    out = json.loads(subprocess.run(cmd, capture_output=True, text=True, timeout=400).stdout or "{}")
                    family[name] = [p.get("title") or p.get("repo") for p in (out.get("ranking") or [])][:3]
                except Exception:
                    pass

    index["searches"].append({"date": f"{datetime.now():%Y-%m-%d %H:%M}", "need": a.need, "top": [f"{x['repo']}/{x['skill']}" for x in main_rows[:3]]})
    INDEX.write_text(json.dumps(index, ensure_ascii=False, indent=1))
    if a.json:
        print(json.dumps({"need": a.need, "lang": lang, "queries": queries, "results": main_rows, "needs_extra": extra,
                          "blocked_here": blocked, "dangerous": danger, "family": family}, ensure_ascii=False, indent=1)); return

    def table(rs):
        out = ["| " + " | ".join(T["cols"]) + " |", "|" + "---|" * len(T["cols"])]
        for i, x in enumerate(rs, 1):
            stat = (f"{x['installs']:,} inst · " if x["installs"] else "") + f"{x['stars'] or 0}⭐"
            j = (f"{x['judge']['score']}/10 {x['judge'].get('reason', '')}" if x["judge"] else "")
            out.append(f"| {i} | [{x['name']}](https://github.com/{x['repo']}/blob/main/{x['path']}) | {x['pts']} | {x['src']} · {stat} | "
                       f"{x['description']} | {j} | {' '.join(x['notes'])} |")
        return out
    out = [f"# {T['title']}: {a.need}", f"{len(cand)} candidates · {len(rows)} SKILL.md read · {datetime.now():%Y-%m-%d}", ""]
    out += table(main_rows) if main_rows else [T["none"]]
    if main_rows:
        out += ["", f"**{T['install']}:** `{main_rows[0]['install']}`"]
    if extra: out += ["", f"## {T['needs']}"] + table(extra[:6])
    if blocked: out += ["", f"## {T['blocked']}"] + [f"- {x['repo']}/{x['skill']} ({x['pts']}) — {', '.join(T[k] for k in x['needs'])}" for x in blocked[:6]]
    if danger: out += ["", f"## {T['danger']}"] + [f"- {x['repo']}/{x['skill']} — {', '.join(T[k] for k in x['danger'])}" for x in danger[:8]]
    if family: out += ["", f"## {T['family']}"] + [f"- **{k}:** {', '.join(v) or '—'}" for k, v in family.items()]
    text = "\n".join(out)
    print(text)
    if a.md: Path(a.md).write_text(text)


if __name__ == "__main__":
    main()
