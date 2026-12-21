"""Builds every visual of the profile README.

Static: banner and footer.
Live: a browser window showing the website with the latest projects (SITE block),
Live, read from the GitHub API on every run (public repos only, minus HIDDEN):
- "newest project" and "last updated" cards (LATEST block of README.md),
- one card per project, most recently updated first (PROJECTS block),
- the French project list (FR block).
A new repo gets its card on the next run, using its GitHub description;
STYLE only overrides how a known repo is shown.

Run from the repo root: python scripts/build.py
"""
import base64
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
    "youlauncher": ("YOUlauncher", "a minecraft launcher and engine written in rust, for windows, switch and android.", "un launcher et un moteur minecraft écrits en rust, pour windows, switch et android.", "#22C55E"),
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


def last_update(repo):
    """(date, card text) of a repo: its latest release, or its last push when it has none.

    A push after a release (a README fix, say) does not count as an update.
    """
    release = latest_release(repo)
    if release:
        return release["published_at"], f"{release['tag_name']} · released {nice_date(release['published_at'])}"
    return repo["pushed_at"], f"updated {nice_date(repo['pushed_at'])}"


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


SITE_URL = f"https://{OWNER.lower()}.github.io/"


def site_window(repos):
    """A browser window showing a small copy of the website, with the four most recently updated projects."""
    rng = random.Random("site")
    # an SVG shown through <img> cannot load other files, so the avatar is embedded
    with urllib.request.urlopen(f"https://github.com/{OWNER}.png?size=176", timeout=30) as r:
        avatar = f"data:{r.headers.get_content_type()};base64,{base64.b64encode(r.read()).decode()}"
    host = SITE_URL.split("//")[1].rstrip("/")
    minis = []
    for i, repo in enumerate(repos[:4]):
        title, en, _, colour = style(repo)
        x, y = 668 + (i % 2) * 248, 168 + (i // 2) * 128
        line = wrap(en, 30, 2)
        text = "".join(f'<text x="{x + 20}" y="{y + 62 + j * 19}" font-family="{FONT}" font-size="13" fill="#a09bc4">{escape(r)}</text>' for j, r in enumerate(line))
        lang = repo["language"] or ""
        minis.append(f'''<g class="in" style="animation-delay:{.3 + i * .15:.2f}s">
      <rect x="{x}" y="{y}" width="232" height="112" rx="12" fill="#ffffff" fill-opacity=".04" stroke="#ffffff" stroke-opacity=".09"/>
      <circle cx="{x + 206}" cy="{y + 24}" r="9" fill="{colour}" opacity=".9"/>
      <text x="{x + 20}" y="{y + 32}" font-family="{FONT}" font-size="16" font-weight="700" fill="#b49dff">{escape(title)}</text>
      {text}
      <circle cx="{x + 24}" cy="{y + 96}" r="4" fill="{LANG_COLOURS.get(lang, "#8B8BA8")}"/>
      <text x="{x + 34}" y="{y + 100}" font-family="{FONT}" font-size="11" fill="#7d78a3">{escape(lang or "project")}</text>
    </g>''')
    cards = "\n    ".join(minis)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 470" width="1200" height="470" role="img" aria-label="my website, {host}">
  <title>{host}</title>
  <defs>
    <clipPath id="win"><rect x="20" y="20" width="1160" height="430" rx="18"/></clipPath>
    <radialGradient id="a" cx="15%" cy="0%" r="60%"><stop offset="0" stop-color="#7e4dff" stop-opacity=".42"/><stop offset="1" stop-color="#7e4dff" stop-opacity="0"/></radialGradient>
    <radialGradient id="b" cx="85%" cy="10%" r="55%"><stop offset="0" stop-color="#3860ff" stop-opacity=".32"/><stop offset="1" stop-color="#3860ff" stop-opacity="0"/></radialGradient>
    <radialGradient id="c" cx="60%" cy="100%" r="50%"><stop offset="0" stop-color="#ff4dbe" stop-opacity=".2"/><stop offset="1" stop-color="#ff4dbe" stop-opacity="0"/></radialGradient>
    <linearGradient id="av" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#b49dff"/><stop offset="1" stop-color="#3860ff"/></linearGradient>
    <linearGradient id="h" x1="0" x2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#c9bbff"/></linearGradient>
  </defs>
  <style>
    .in {{ opacity:0; animation: in .9s ease-out forwards; }}
    @keyframes in {{ from {{ opacity:0; transform: translateY(10px) }} to {{ opacity:1; transform:none }} }}
    .caret {{ animation: blink 1.1s steps(1) infinite; }}
    @keyframes blink {{ 50% {{ opacity:0 }} }}
  </style>
  <rect x="20" y="20" width="1160" height="430" rx="18" fill="#07060f"/>
  <g clip-path="url(#win)">
    <rect x="20" y="20" width="1160" height="430" fill="url(#a)"/>
    <rect x="20" y="20" width="1160" height="430" fill="url(#b)"/>
    <rect x="20" y="20" width="1160" height="430" fill="url(#c)"/>
    {stars(rng, 1200, 470, 90, 1.3)}
    <rect x="20" y="20" width="1160" height="52" fill="#0d0b1c" fill-opacity=".92"/>
    <line x1="20" y1="72" x2="1180" y2="72" stroke="#ffffff" stroke-opacity=".08"/>
    <circle cx="50" cy="46" r="7" fill="#ff5f57"/><circle cx="74" cy="46" r="7" fill="#febc2e"/><circle cx="98" cy="46" r="7" fill="#28c840"/>
    <rect x="380" y="31" width="440" height="30" rx="15" fill="#ffffff" fill-opacity=".06" stroke="#ffffff" stroke-opacity=".08"/>
    <g transform="translate(404 39)" fill="none" stroke="#a09bc4" stroke-width="1.6"><rect x="0" y="6" width="11" height="9" rx="2"/><path d="M2.5 6 V3.5 a3 3 0 0 1 6 0 V6"/></g>
    <text x="426" y="51" font-family="{FONT}" font-size="15" fill="#ece9ff">{host}<tspan class="caret" fill="#b49dff">|</tspan></text>

    <g class="in">
      <circle cx="140" cy="160" r="47" fill="url(#av)"/>
      <clipPath id="face"><circle cx="140" cy="160" r="44"/></clipPath>
      <image href="{avatar}" x="96" y="116" width="88" height="88" clip-path="url(#face)" preserveAspectRatio="xMidYMid slice"/>
      <text x="96" y="268" font-family="{FONT}" font-size="64" font-weight="800" letter-spacing="-2" fill="url(#h)">Bloom</text>
      <text x="98" y="306" font-family="{FONT}" font-size="17" fill="#a09bc4">I build tools: Discord clients and bots, Python</text>
      <text x="98" y="330" font-family="{FONT}" font-size="17" fill="#a09bc4">scripts, and whatever makes my day easier.</text>
    </g>
    <g class="in" style="animation-delay:.2s" font-family="{FONT}" font-size="15" font-weight="600">
      <rect x="98" y="358" width="104" height="40" rx="20" fill="#8b6cff"/><text x="150" y="383" text-anchor="middle" fill="#fff">GitHub</text>
      <rect x="214" y="358" width="110" height="40" rx="20" fill="none" stroke="#ffffff" stroke-opacity=".18"/><text x="269" y="383" text-anchor="middle" fill="#ece9ff">Discord</text>
      <rect x="336" y="358" width="116" height="40" rx="20" fill="none" stroke="#ffffff" stroke-opacity=".18"/><text x="394" y="383" text-anchor="middle" fill="#ece9ff">Voidcord</text>
    </g>

    <text x="668" y="142" font-family="{FONT}" font-size="22" font-weight="700" fill="#ece9ff">My projects</text>
    {cards}
  </g>
  <rect x="20.5" y="20.5" width="1159" height="429" rx="18" fill="none" stroke="#ffffff" stroke-opacity=".12"/>
</svg>
'''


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

    repos = fetch_repos()
    updates = {r["name"]: last_update(r) for r in repos}
    repos.sort(key=lambda r: updates[r["name"]][0], reverse=True)
    meta = {name: text for name, (_, text) in updates.items()}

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
    site = write_card("site.svg", site_window(repos))
    readme = replace_block(readme, "SITE", f'<a href="{SITE_URL}"><img src="{site}" width="100%" alt="my website: {SITE_URL}"/></a>')
    readme = replace_block(readme, "LATEST", "\n".join(latest))
    readme = replace_block(readme, "PROJECTS", "\n".join(cards))
    readme = replace_block(readme, "FR", "\n".join(french))
    with open("README.md", "w", encoding="utf-8", newline="\n") as f:
        f.write(readme)


if __name__ == "__main__":
    main()
