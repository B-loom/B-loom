"""Builds every visual of the profile README.

Static: banner and footer.
Live, read from the GitHub API on every run (public repos only, minus HIDDEN):
- "newest project" and "last updated" cards (LATEST block of README.md),
- one card per project, most recently pushed first (PROJECTS block),
- the French project list (FR block).
A new repo gets its card on the next run, using its GitHub description;
STYLE only overrides how a known repo is shown.

Run from the repo root: python scripts/build.py
"""
import datetime
import hashlib
import json
import os
import random
import re
import urllib.error
import urllib.request
from xml.sax.saxutils import escape

OWNER = os.environ.get("GITHUB_REPOSITORY_OWNER", "B-loom")
ASSETS = "assets"
# repos never shown on the profile: this profile repo and the website
HIDDEN = {OWNER.lower(), f"{OWNER.lower()}.github.io"}
FONT = "'Segoe UI','Inter',-apple-system,Helvetica,Arial,sans-serif"

# optional per-repo look (key = repo name in lower case): title, english text, french text, planet colour.
# a repo missing here still gets a card, with its GitHub name and description.
STYLE = {
    "youlauncher": ("YOUlauncher", "a minecraft launcher and engine written in rust. windows now, switch and android soon.", "un launcher et un moteur minecraft écrits en rust. windows pour l'instant, switch et android bientôt.", "#22C55E"),
    "voidcord": ("Voidcord", "all your discord accounts and bots in one desktop app.", "tous tes comptes et bots discord dans une seule appli de bureau.", "#8B5CF6"),
    "voidcord-apk": ("Voidcord APK", "voidcord on android.", "voidcord sur android.", "#C084FC"),
    "wallpaper-studio": ("Wallpaper Studio", "animated wallpapers behind your windows icons, with a day/night schedule.", "fonds d'écran animés derrière les icônes windows, avec planning jour/nuit.", "#38BDF8"),
    "switch-themes-studio": ("Switch Themes Studio", "make your own nintendo switch themes (.nxtheme). windows app + website.", "crée tes thèmes nintendo switch (.nxtheme), appli windows + site.", "#F472B6"),
    "multi-manager-roblox": ("Multi-Manager Roblox", "run a bunch of roblox clients side by side, one account each.", "plusieurs clients roblox côte à côte, un compte chacun.", "#F59E0B"),
    "discord-bot-client-web": ("Bot Client Web", "drive your discord bot from the browser. no extension, no server.", "pilote ton bot discord depuis le navigateur, sans extension ni serveur.", "#34D399"),
}
PLANETS = ["#8B5CF6", "#38BDF8", "#F472B6", "#F59E0B", "#34D399", "#22C55E", "#C084FC", "#FB7185"]

LANG_COLOURS = {
    "TypeScript": "#3178C6", "JavaScript": "#F1E05A", "Python": "#3572A5",
    "C#": "#178600", "HTML": "#E34C26", "CSS": "#663399", "Lua": "#000080", "Luau": "#00A2FF",
    "Rust": "#DEA584", "Java": "#B07219", "C++": "#F34B7D", "C": "#555555", "Go": "#00ADD8",
}


def stars(rng, w, h, n, rmax=1.5):
    out = []
    for _ in range(n):
        out.append(
            f'<circle cx="{rng.uniform(0, w):.0f}" cy="{rng.uniform(0, h):.0f}" r="{rng.uniform(.4, rmax):.1f}" fill="#fff">'
            f'<animate attributeName="opacity" values="1;{rng.uniform(.15, .4):.2f};1" dur="{rng.uniform(2, 6):.1f}s" '
            f'begin="-{rng.uniform(0, 5):.1f}s" repeatCount="indefinite"/></circle>'
        )
    return "\n    ".join(out)


def wrap(text, width=44, lines=2):
    words, rows, row = text.split(), [], ""
    for word in words:
        if len(row) + len(word) + 1 > width and row:
            rows.append(row)
            row = word
        else:
            row = f"{row} {word}".strip()
    rows.append(row)
    if len(rows) > lines:
        rows = rows[:lines]
        rows[-1] = rows[-1][: width - 1].rstrip() + "…"
    return rows


def banner():
    rng = random.Random(7)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 320" width="1200" height="320" role="img" aria-label="hey, i'm Bloom. small apps, made for fun.">
  <title>Bloom</title>
  <defs>
    <clipPath id="c"><rect width="1200" height="320" rx="20"/></clipPath>
    <radialGradient id="n1" cx="22%" cy="75%" r="55%"><stop offset="0" stop-color="#7C3AED" stop-opacity=".5"/><stop offset="1" stop-color="#7C3AED" stop-opacity="0"/></radialGradient>
    <radialGradient id="n2" cx="72%" cy="15%" r="50%"><stop offset="0" stop-color="#2563EB" stop-opacity=".4"/><stop offset="1" stop-color="#2563EB" stop-opacity="0"/></radialGradient>
    <radialGradient id="n3" cx="55%" cy="100%" r="40%"><stop offset="0" stop-color="#DB2777" stop-opacity=".3"/><stop offset="1" stop-color="#DB2777" stop-opacity="0"/></radialGradient>
    <radialGradient id="pl" cx="35%" cy="30%" r="75%"><stop offset="0" stop-color="#DDD6FE"/><stop offset=".55" stop-color="#7C3AED"/><stop offset="1" stop-color="#1E1B4B"/></radialGradient>
    <linearGradient id="t" x1="0" x2="1"><stop offset="0" stop-color="#F5F3FF"/><stop offset=".55" stop-color="#C4B5FD"/><stop offset="1" stop-color="#7DD3FC"/></linearGradient>
    <linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient>
  </defs>
  <g clip-path="url(#c)">
    <rect width="1200" height="320" fill="#05030f"/>
    <rect width="1200" height="320" fill="url(#n1)"/>
    <rect width="1200" height="320" fill="url(#n2)"/>
    <rect width="1200" height="320" fill="url(#n3)"/>
    {stars(rng, 1200, 320, 150)}
    <g transform="rotate(-25)">
      <rect x="-200" y="290" width="160" height="2" rx="1" fill="url(#sh)" opacity="0">
        <animate id="s" attributeName="x" values="-200;1500" dur="2.2s" begin="1s;s.end+6s"/>
        <animate attributeName="opacity" values="0;1;1;0" dur="2.2s" begin="1s;s.end+6s"/>
      </rect>
    </g>
    <g transform="translate(960 160)">
      <ellipse rx="150" ry="34" fill="none" stroke="#A78BFA" stroke-opacity=".3" stroke-width="10" transform="rotate(-18)"/>
      <circle r="78" fill="url(#pl)"/>
      <path d="M -150 0 A 150 34 0 0 0 150 0" transform="rotate(-18)" fill="none" stroke="#C4B5FD" stroke-opacity=".55" stroke-width="10"/>
      <circle r="6" fill="#F0ABFC"><animateMotion dur="10s" repeatCount="indefinite" path="M 0 -108 A 108 108 0 1 1 -0.1 -108"/></circle>
    </g>
    <text x="82" y="118" font-family="{FONT}" font-size="26" font-weight="500" fill="#C4B5FD">hey, i’m</text>
    <text x="76" y="222" font-family="{FONT}" font-size="120" font-weight="800" letter-spacing="-4" fill="url(#t)">Bloom</text>
    <text x="82" y="270" font-family="{FONT}" font-size="24" font-weight="500" fill="#A1A1C7">small apps, made for fun · france</text>
  </g>
</svg>
'''


def footer():
    rng = random.Random(11)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 70" width="1200" height="70" role="img" aria-label="thanks for stopping by">
  <defs>
    <clipPath id="c"><rect width="1200" height="70" rx="14"/></clipPath>
    <linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="#140f33"/><stop offset=".5" stop-color="#2a0b4a"/><stop offset="1" stop-color="#0f1a3d"/></linearGradient>
  </defs>
  <g clip-path="url(#c)">
    <rect width="1200" height="70" fill="url(#g)"/>
    {stars(rng, 1200, 70, 55, 1.2)}
    <text x="600" y="41" text-anchor="middle" font-family="{FONT}" font-size="16" font-weight="500" fill="#C4B5FD">thanks for stopping by ✦</text>
  </g>
</svg>
'''


def card(seed, label, title, desc, lang, colour, meta=""):
    rng = random.Random(seed)
    rows = wrap(desc)
    desc_svg = "".join(
        f'<text x="34" y="{108 + i * 24}" font-family="{FONT}" font-size="17" fill="#C9C6E6">{escape(r)}</text>' for i, r in enumerate(rows)
    )
    dot = LANG_COLOURS.get(lang, "#8B8BA8")
    foot = escape(" · ".join(x for x in (lang, meta) if x))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 190" width="600" height="190" role="img" aria-label="{escape(title)}">
  <defs>
    <clipPath id="c"><rect width="600" height="190" rx="16"/></clipPath>
    <radialGradient id="glow" cx="88%" cy="40%" r="55%"><stop offset="0" stop-color="{colour}" stop-opacity=".35"/><stop offset="1" stop-color="{colour}" stop-opacity="0"/></radialGradient>
    <radialGradient id="pl" cx="35%" cy="30%" r="75%"><stop offset="0" stop-color="#fff" stop-opacity=".85"/><stop offset=".35" stop-color="{colour}"/><stop offset="1" stop-color="#0b0820"/></radialGradient>
  </defs>
  <g clip-path="url(#c)">
    <rect width="600" height="190" fill="#0b0820"/>
    <rect width="600" height="190" fill="url(#glow)"/>
    {stars(rng, 600, 190, 40, 1.2)}
    <g transform="translate(520 78)">
      <circle r="34" fill="url(#pl)"><animateTransform attributeName="transform" type="translate" values="0 0;0 -4;0 0" dur="{rng.uniform(5, 8):.1f}s" repeatCount="indefinite"/></circle>
      <ellipse rx="56" ry="11" fill="none" stroke="{colour}" stroke-opacity=".5" stroke-width="3" transform="rotate(-16)"/>
    </g>
    <rect x=".5" y=".5" width="599" height="189" rx="16" fill="none" stroke="#2e2758"/>
    <text x="34" y="44" font-family="{FONT}" font-size="12" font-weight="700" letter-spacing="2.5" fill="{colour}">{escape(label.upper())}</text>
    <text x="34" y="78" font-family="{FONT}" font-size="28" font-weight="700" fill="#F5F3FF">{escape(title)}</text>
    {desc_svg}
    <circle cx="40" cy="165" r="5" fill="{dot}"/>
    <text x="52" y="170" font-family="{FONT}" font-size="14" fill="#8B87B5">{foot}</text>
  </g>
</svg>
'''


def api(path):
    req = urllib.request.Request(f"https://api.github.com{path}", headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-readme-build"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def fetch_repos():
    repos = api(f"/users/{OWNER}/repos?per_page=100&type=owner")
    return [x for x in repos if not x["fork"] and not x["private"] and x["name"].lower() not in HIDDEN]


def latest_release(repo):
    try:
        return api(f"/repos/{repo['full_name']}/releases/latest")
    except urllib.error.HTTPError as e:
        if e.code == 404:  # no release yet
            return None
        raise


def updated_meta(repo):
    """'v1.3.2 · released 4 dec 2026' when the last push was a release, else 'updated <date>'."""
    release = latest_release(repo)
    if release and release["published_at"][:10] >= repo["pushed_at"][:10]:
        return f"{release['tag_name']} · released {nice_date(release['published_at'])}"
    return f"updated {nice_date(repo['pushed_at'])}"


def nice_date(iso):
    d = datetime.datetime.fromisoformat(iso.replace("Z", "+00:00"))
    return f"{d.day} {d.strftime('%b').lower()} {d.year}"


def style(repo):
    """(title, english text, french text, planet colour) for a repo."""
    known = STYLE.get(repo["name"].lower())
    if known:
        return known
    desc = repo["description"] or "no description yet."
    colour = PLANETS[int(hashlib.sha1(repo["name"].encode()).hexdigest(), 16) % len(PLANETS)]
    return repo["name"], desc, desc, colour


def write(name, svg):
    with open(os.path.join(ASSETS, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)


def write_card(file, svg):
    """Write a card and return its <img> URL; the content hash in the URL makes GitHub drop its cached copy."""
    write(file, svg)
    return f"assets/{file}?v={hashlib.sha1(svg.encode()).hexdigest()[:8]}"


def replace_block(readme, name, body):
    pattern = rf"<!-- {name}:START -->.*?<!-- {name}:END -->"
    assert re.search(pattern, readme, flags=re.S), f"{name} markers missing from README.md"
    return re.sub(pattern, lambda _: f"<!-- {name}:START -->\n{body}\n<!-- {name}:END -->", readme, flags=re.S)


def main():
    os.makedirs(ASSETS, exist_ok=True)
    write("banner.svg", banner())
    write("footer.svg", footer())

    repos = sorted(fetch_repos(), key=lambda r: r["pushed_at"], reverse=True)
    meta = {r["name"]: updated_meta(r) for r in repos}

    newest = max(repos, key=lambda r: r["created_at"])
    updated = repos[0]
    latest = []
    for file, label, repo, info in (
        ("latest-new.svg", "newest project", newest, f"created {nice_date(newest['created_at'])}"),
        ("latest-updated.svg", "last updated", updated, meta[updated["name"]]),
    ):
        title, en, _, colour = style(repo)
        url = write_card(file, card(file, label, title, en, repo["language"] or "", colour, info))
        latest.append(f'<a href="{repo["html_url"]}"><img src="{url}" width="49%" alt="{escape(label)}: {escape(title)}"/></a>')

    # cards of repos that are gone or hidden must not linger
    for old in os.listdir(ASSETS):
        if old.startswith("project-") and old.endswith(".svg"):
            os.remove(os.path.join(ASSETS, old))
    cards, french = [], []
    for repo in repos:
        title, en, fr, colour = style(repo)
        lang = repo["language"] or ""
        url = write_card(f"project-{repo['name'].lower()}.svg", card(repo["name"], lang or "project", title, en, lang, colour, meta[repo["name"]]))
        cards.append(f'<a href="{repo["html_url"]}"><img src="{url}" width="49%" alt="{escape(title)}"/></a>')
        french.append(f"- [{title}]({repo['html_url']}) : {fr}")

    with open("README.md", encoding="utf-8") as f:
        readme = f.read()
    readme = replace_block(readme, "LATEST", "\n".join(latest))
    readme = replace_block(readme, "PROJECTS", "\n".join(cards))
    readme = replace_block(readme, "FR", "\n".join(french))
    with open("README.md", "w", encoding="utf-8", newline="\n") as f:
        f.write(readme)


if __name__ == "__main__":
    main()
