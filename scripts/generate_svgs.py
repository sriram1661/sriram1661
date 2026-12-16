import os
import re
import html
import hashlib
import requests
from datetime import datetime, timezone

USERNAME = "sriram1661"
GITHUB_TOKEN = os.environ.get("GH_TOKEN", "")
OUTPUT_DIR = "assets"

# Fallback slugs if a repo is private or uses a different name
PROJECTS = [
    {
        "keywords": ["rental", "property"],
        "name": "Rental & Property Management API",
        "repo": "rental-management",
        "desc": "Production backend with JWT auth, RBAC, and automated billing pipelines.",
        "stack": "FastAPI • PostgreSQL • Docker",
    },
    {
        "keywords": ["depression", "nlp", "social"],
        "name": "Depression Detection in Social Media",
        "repo": "depression-detection",
        "desc": "NLP & ML classification pipeline identifying depressive markers in social text.",
        "stack": "Scikit-Learn • NLP • TF-IDF",
    },
    {
        "keywords": ["digit", "mnist", "handwritten"],
        "name": "Handwritten Digit Recognition",
        "repo": "handwritten-digit-recognition",
        "desc": "Deep learning CNN architecture trained for high-accuracy digit classification.",
        "stack": "TensorFlow / Keras • CNN • MNIST",
    },
]

THEMES = {
    "dark": {
        "bg": "#0b0c10",
        "card": "#111319",
        "border": "#2a1215",
        "text": "#f1f5f9",
        "muted": "#8b949e",
        "accent": "#ff2a2a",
        "accent_soft": "#991b1b",
        "grid_0": "#161821",
        "grid_1": "#450a0a",
        "grid_2": "#7f1d1d",
        "grid_3": "#dc2626",
        "grid_4": "#ff2a2a",
    },
    "light": {
        "bg": "#ffffff",
        "card": "#f8fafc",
        "border": "#fecaca",
        "text": "#0f172a",
        "muted": "#475569",
        "accent": "#dc2626",
        "accent_soft": "#fca5a5",
        "grid_0": "#f1f5f9",
        "grid_1": "#fecaca",
        "grid_2": "#f87171",
        "grid_3": "#dc2626",
        "grid_4": "#991b1b",
    },
}

PIXEL_FONT = {
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
}


def esc(value):
    return html.escape(str(value), quote=True)


def wrap_text(text, max_chars=34, max_lines=3):
    words = text.split()
    lines, current = [], []
    for word in words:
        trial = " ".join(current + [word])
        if len(trial) <= max_chars:
            current.append(word)
        else:
            if current:
                lines.append(" ".join(current))
            current = [word]
    if current:
        lines.append(" ".join(current))
    return lines[:max_lines]


def fetch_github_stats():
    fallback = {
        "commits": 0,
        "prs": 0,
        "issues": 0,
        "stars": 0,
        "repos": 11,
        "total_contributions": 24,
        "current_streak": 1,
        "longest_streak": 3,
        "languages": [
            ("Python", 64.0, "#ff2a2a"),
            ("SQL", 18.0, "#dc2626"),
            ("Shell", 11.0, "#991b1b"),
            ("Dockerfile", 7.0, "#f87171"),
        ],
        "weeks": [],
        "repo_nodes": [],
    }

    if not GITHUB_TOKEN:
        return fallback

    query = """
    query($login: String!) {
      user(login: $login) {
        repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
          totalCount
          nodes {
            name
            url
            description
            stargazerCount
            languages(first: 5, orderBy: {field: SIZE, direction: DESC}) {
              edges {
                size
                node { name }
              }
            }
          }
        }
        contributionsCollection {
          totalCommitContributions
          totalPullRequestContributions
          totalIssueContributions
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                contributionCount
                date
              }
            }
          }
        }
      }
    }
    """
    try:
        res = requests.post(
            "https://api.github.com/graphql",
            json={"query": query, "variables": {"login": USERNAME}},
            headers={"Authorization": f"Bearer {GITHUB_TOKEN}"},
            timeout=15,
        )
        res.raise_for_status()
        data = res.json()["data"]["user"]
        contrib = data["contributionsCollection"]
        cal = contrib["contributionCalendar"]
        repos = data["repositories"]["nodes"]

        stars = sum(r["stargazerCount"] for r in repos)
        lang_bytes = {}
        for r in repos:
            for edge in r["languages"]["edges"]:
                name = edge["node"]["name"]
                lang_bytes[name] = lang_bytes.get(name, 0) + edge["size"]

        total_bytes = sum(lang_bytes.values()) or 1
        sorted_langs = sorted(lang_bytes.items(), key=lambda x: x[1], reverse=True)[:4]
        palette = ["#ff2a2a", "#dc2626", "#991b1b", "#f87171"]
        languages = [
            (name, round((size / total_bytes) * 100, 1), palette[idx % len(palette)])
            for idx, (name, size) in enumerate(sorted_langs)
        ]

        days = [d for w in cal["weeks"] for d in w["contributionDays"]]
        longest = running = 0
        for d in days:
            if d["contributionCount"] > 0:
                running += 1
                longest = max(longest, running)
            else:
                running = 0

        current = 0
        for d in reversed(days[:-1]):
            if d["contributionCount"] > 0:
                current += 1
            else:
                break
        if days and days[-1]["contributionCount"] > 0:
            current += 1

        return {
            "commits": contrib["totalCommitContributions"],
            "prs": contrib["totalPullRequestContributions"],
            "issues": contrib["totalIssueContributions"],
            "stars": stars,
            "repos": data["repositories"]["totalCount"],
            "total_contributions": cal["totalContributions"],
            "current_streak": current,
            "longest_streak": longest,
            "languages": languages or fallback["languages"],
            "weeks": cal["weeks"][-26:],
            "repo_nodes": repos,
        }
    except Exception as exc:
        print(f"Using fallback stats ({exc})")
        return fallback


def resolve_projects(repo_nodes):
    """Match configured projects to real GitHub repository URLs and descriptions."""
    resolved = []
    for proj in PROJECTS:
        item = dict(proj)
        item["url"] = f"https://github.com/{USERNAME}/{proj['repo']}"
        for node in repo_nodes:
            haystack = f"{node['name']} {node.get('description') or ''}".lower()
            if any(kw in haystack for kw in proj["keywords"]):
                item["repo"] = node["name"]
                item["url"] = node["url"]
                if node.get("description"):
                    item["desc"] = node["description"]
                break
        resolved.append(item)
    return resolved


def update_readme_links(resolved_projects):
    """Update the 3 project links in README.md with the resolved repository URLs."""
    readme_path = "README.md"
    if not os.path.exists(readme_path):
        return
    with open(readme_path, "r", encoding="utf-8") as f:
        content = f.read()

    links_block = (
        f"**[Rental & Property Management API]({resolved_projects[0]['url']})** &nbsp;•&nbsp;\n"
        f"**[Depression Detection in Social Media (ML)]({resolved_projects[1]['url']})** &nbsp;•&nbsp;\n"
        f"**[Handwritten Digit Recognition (DL)]({resolved_projects[2]['url']})**"
    )

    pattern = (
        r"\*\*\[Rental & Property Management API\]\([^\)]+\)\*\*.*?"
        r"\*\*\[Handwritten Digit Recognition \(DL\)\]\([^\)]+\)\*\*"
    )
    updated, count = re.subn(pattern, links_block, content, flags=re.DOTALL)
    if count > 0 and updated != content:
        with open(readme_path, "w", encoding="utf-8") as f:
            f.write(updated)


def seeded_delay(seed_str, max_delay=1.6):
    h = int(hashlib.md5(seed_str.encode()).hexdigest()[:8], 16)
    return round((h % 1000) / 1000.0 * max_delay, 2)


def build_hero_svg(theme_name):
    t = THEMES[theme_name]
    word = "SRIRAAM"
    sq, gap, letter_gap = 13, 3, 14
    start_x, start_y = 46, 48

    rects = []
    for row in range(13):
        for col in range(48):
            gx = 20 + col * (sq + gap)
            gy = 16 + row * (sq + gap)
            rects.append(
                f'<rect x="{gx}" y="{gy}" width="{sq}" height="{sq}" rx="2" fill="{t["grid_0"]}" opacity="0.55"/>'
            )

    cursor_x = start_x
    for idx, ch in enumerate(word):
        glyph = PIXEL_FONT[ch]
        for r, row_str in enumerate(glyph):
            for c, bit in enumerate(row_str):
                if bit == "1":
                    px = cursor_x + c * (sq + gap)
                    py = start_y + r * (sq + gap)
                    delay = seeded_delay(f"{idx}-{r}-{c}", 1.4)
                    rects.append(
                        f'<rect class="px" x="{px}" y="{py}" width="{sq}" height="{sq}" rx="2.5" '
                        f'fill="{t["accent"]}" style="animation-delay:{delay}s"/>'
                    )
        cursor_x += 5 * (sq + gap) + letter_gap

    return f"""<svg width="840" height="250" viewBox="0 0 840 250" xmlns="http://www.w3.org/2000/svg">
  <style>
    .mono {{ font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace; }}
    .px {{
      opacity: 0;
      animation: popIn 0.45s cubic-bezier(0.22, 1, 0.36, 1) forwards, pulseGlow 3.2s ease-in-out infinite 1.8s;
    }}
    .fade {{ opacity: 0; animation: fadeUp 0.7s ease forwards 0.9s; }}
    @keyframes popIn {{
      0% {{ opacity: 0; transform: scale(0.3); }}
      100% {{ opacity: 1; transform: scale(1); }}
    }}
    @keyframes pulseGlow {{
      0%, 100% {{ fill: {t["accent"]}; }}
      50% {{ fill: {t["grid_3"]}; }}
    }}
    @keyframes fadeUp {{
      from {{ opacity: 0; transform: translateY(6px); }}
      to {{ opacity: 1; transform: translateY(0); }}
    }}
  </style>
  <rect x="1" y="1" width="838" height="248" rx="12" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.5"/>
  {''.join(rects)}
  <g class="fade">
    <text x="46" y="192" class="mono" font-size="14" font-weight="700" fill="{t["text"]}">
      $ whoami  <tspan fill="{t["accent"]}">//</tspan>  Python Backend &amp; DevOps Engineer
    </text>
    <text x="46" y="216" class="mono" font-size="12" fill="{t["muted"]}">
      FastAPI • Django • DevOps • AI   |   Tamil Nadu, India   |   @{esc(USERNAME)}
    </text>
  </g>
</svg>"""


def build_about_stack_svg(theme_name):
    t = THEMES[theme_name]
    logs = [
        ("HEAD -> main", "Building scalable FastAPI & PostgreSQL backends + CKA Kubernetes labs", "Now"),
        ("feat(ml-dl)", "Applied NLP & CNN modeling: Depression Detection & Digit Recognition", "Projects"),
        ("work(prod)", "Product Engineer @ Codingmart Technologies — Microservices & Elasticsearch", "2022–2025"),
        ("edu(cs)", "B.E. Computer Science & Engineering — Kongu Engineering College", "2019–2023"),
    ]

    stack_items = [
        "Python", "FastAPI", "Django", "PostgreSQL", "Redis",
        "Elasticsearch", "Kafka", "Docker", "Kubernetes", "Terraform",
        "AWS", "GCP", "Scikit-Learn", "TensorFlow", "Linux",
    ]

    log_nodes = []
    for i, (branch, desc, tag) in enumerate(logs):
        y = 74 + i * 44
        delay = round(0.2 + i * 0.2, 2)
        line = (
            f'<line x1="42" y1="{y+8}" x2="42" y2="{y+36}" stroke="{t["accent_soft"]}" stroke-width="2"/>'
            if i < len(logs) - 1
            else ""
        )
        log_nodes.append(
            f'<g class="row" style="animation-delay:{delay}s">'
            f'{line}'
            f'<rect x="36" y="{y-6}" width="12" height="12" rx="2.5" fill="{t["accent"]}"/>'
            f'<text x="60" y="{y+3}" class="mono" font-size="11.5" font-weight="700" fill="{t["accent"]}">[{esc(branch)}]</text>'
            f'<text x="165" y="{y+3}" class="mono" font-size="11.5" fill="{t["text"]}">{esc(desc)}</text>'
            f'<text x="795" y="{y+3}" text-anchor="end" class="mono" font-size="11" fill="{t["muted"]}">{esc(tag)}</text>'
            f"</g>"
        )

    pills = []
    for i, item in enumerate(stack_items):
        col = i % 5
        row = i // 5
        px = 34 + col * 156
        py = 294 + row * 38
        delay = round(0.4 + i * 0.06, 2)
        pills.append(
            f'<g class="row" style="animation-delay:{delay}s">'
            f'<rect x="{px}" y="{py}" width="144" height="28" rx="6" fill="{t["card"]}" stroke="{t["border"]}"/>'
            f'<rect x="{px+10}" y="{py+10}" width="8" height="8" rx="1.5" fill="{t["accent"]}"/>'
            f'<text x="{px+26}" y="{py+18}" class="mono" font-size="11.5" fill="{t["text"]}">{esc(item)}</text>'
            f"</g>"
        )

    return f"""<svg width="840" height="425" viewBox="0 0 840 425" xmlns="http://www.w3.org/2000/svg">
  <style>
    .mono {{ font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace; }}
    .row {{ opacity: 0; animation: slideIn 0.5s ease forwards; }}
    @keyframes slideIn {{
      from {{ opacity: 0; transform: translateX(-8px); }}
      to {{ opacity: 1; transform: translateX(0); }}
    }}
  </style>
  <rect x="1" y="1" width="838" height="423" rx="12" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.5"/>
  <text x="34" y="36" class="mono" font-size="13" font-weight="700" fill="{t["accent"]}">&gt; git log --graph --oneline --decorate</text>
  {''.join(log_nodes)}
  <line x1="34" y1="252" x2="806" y2="252" stroke="{t["border"]}" stroke-width="1"/>
  <text x="34" y="278" class="mono" font-size="13" font-weight="700" fill="{t["accent"]}">&gt; ls ~/stack | wc -l  <tspan fill="{t["muted"]}" font-weight="400">// 15 core technologies</tspan></text>
  {''.join(pills)}
</svg>"""


def build_stats_svg(theme_name, stats):
    t = THEMES[theme_name]
    metrics = [
        ("Commits", stats["commits"], 500),
        ("PRs", stats["prs"], 50),
        ("Issues", stats["issues"], 30),
        ("Stars", stats["stars"], 40),
        ("Repos", stats["repos"], 25),
    ]

    bars = []
    for idx, (label, val, cap) in enumerate(metrics):
        bx = 44 + idx * 72
        filled_blocks = max(2, min(10, round((val / max(cap, 1)) * 10)))
        for b in range(10):
            by = 178 - b * 13
            is_active = b < filled_blocks
            color = t["accent"] if is_active else t["grid_0"]
            delay = round(0.15 + b * 0.08 + idx * 0.05, 2)
            cls = 'class="sq"' if is_active else ""
            bars.append(
                f'<rect {cls} x="{bx}" y="{by}" width="36" height="10" rx="2" fill="{color}" style="animation-delay:{delay}s"/>'
            )
        bars.append(
            f'<text x="{bx+18}" y="52" text-anchor="middle" class="mono" font-size="12" font-weight="700" fill="{t["text"]}">{esc(val)}</text>'
        )
        bars.append(
            f'<text x="{bx+18}" y="208" text-anchor="middle" class="mono" font-size="10.5" fill="{t["muted"]}">{esc(label)}</text>'
        )

    waffle = []
    cells = []
    for name, pct, color in stats["languages"]:
        count = max(1, round(pct))
        cells.extend([color] * count)
    cells = (cells + [t["grid_0"]] * 100)[:100]

    for i, c in enumerate(cells):
        r, col = i // 10, i % 10
        wx = 455 + col * 15
        wy = 60 + r * 15
        delay = round((i % 20) * 0.04, 2)
        waffle.append(
            f'<rect class="sq" x="{wx}" y="{wy}" width="12" height="12" rx="2" fill="{c}" style="animation-delay:{delay}s"/>'
        )

    legend = []
    for idx, (name, pct, color) in enumerate(stats["languages"]):
        ly = 74 + idx * 32
        legend.append(
            f'<rect x="625" y="{ly-9}" width="10" height="10" rx="2" fill="{color}"/>'
            f'<text x="642" y="{ly}" class="mono" font-size="11.5" font-weight="700" fill="{t["text"]}">{esc(name[:15])}</text>'
            f'<text x="802" y="{ly}" text-anchor="end" class="mono" font-size="11" fill="{t["muted"]}">{esc(pct)}%</text>'
        )

    return f"""<svg width="840" height="235" viewBox="0 0 840 235" xmlns="http://www.w3.org/2000/svg">
  <style>
    .mono {{ font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace; }}
    .sq {{ opacity: 0; animation: fadeBlock 0.4s ease forwards; }}
    @keyframes fadeBlock {{
      from {{ opacity: 0; transform: scale(0.7); }}
      to {{ opacity: 1; transform: scale(1); }}
    }}
  </style>
  <rect x="1" y="1" width="408" height="233" rx="12" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.5"/>
  <text x="28" y="30" class="mono" font-size="12.5" font-weight="700" fill="{t["accent"]}">&gt; stats --activity</text>
  {''.join(bars)}

  <rect x="429" y="1" width="410" height="233" rx="12" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.5"/>
  <text x="455" y="30" class="mono" font-size="12.5" font-weight="700" fill="{t["accent"]}">&gt; languages --matrix</text>
  {''.join(waffle)}
  {''.join(legend)}
</svg>"""


def build_streak_svg(theme_name, stats):
    t = THEMES[theme_name]
    weeks = stats["weeks"]
    cells = []

    for w_idx in range(26):
        for d_idx in range(7):
            count = 0
            if w_idx < len(weeks) and d_idx < len(weeks[w_idx]["contributionDays"]):
                count = weeks[w_idx]["contributionDays"][d_idx]["contributionCount"]

            if count == 0:
                fill = t["grid_0"]
            elif count <= 2:
                fill = t["grid_1"]
            elif count <= 5:
                fill = t["grid_2"]
            elif count <= 9:
                fill = t["grid_3"]
            else:
                fill = t["grid_4"]

            cx = 34 + w_idx * 16
            cy = 58 + d_idx * 16
            delay = round(w_idx * 0.035, 2)
            cells.append(
                f'<rect class="heat" x="{cx}" y="{cy}" width="12" height="12" rx="2.5" fill="{fill}" style="animation-delay:{delay}s"/>'
            )

    summary = [
        ("TOTAL CONTRIBUTIONS", str(stats["total_contributions"])),
        ("CURRENT STREAK", f"{stats['current_streak']} days"),
        ("LONGEST STREAK", f"{stats['longest_streak']} days"),
    ]
    cards = []
    for idx, (label, val) in enumerate(summary):
        sx = 478 + idx * 114
        cards.append(
            f'<rect x="{sx}" y="58" width="104" height="108" rx="8" fill="{t["card"]}" stroke="{t["border"]}"/>'
            f'<text x="{sx+52}" y="106" text-anchor="middle" class="mono" font-size="16" font-weight="700" fill="{t["accent"]}">{esc(val)}</text>'
            f'<text x="{sx+52}" y="132" text-anchor="middle" class="mono" font-size="8.5" fill="{t["muted"]}">{esc(label)}</text>'
        )

    return f"""<svg width="840" height="195" viewBox="0 0 840 195" xmlns="http://www.w3.org/2000/svg">
  <style>
    .mono {{ font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace; }}
    .heat {{ opacity: 0; animation: reveal 0.4s ease forwards; }}
    @keyframes reveal {{
      from {{ opacity: 0; }}
      to {{ opacity: 1; }}
    }}
  </style>
  <rect x="1" y="1" width="838" height="193" rx="12" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.5"/>
  <text x="34" y="34" class="mono" font-size="12.5" font-weight="700" fill="{t["accent"]}">&gt; streak --contributions (last 26 weeks)</text>
  {''.join(cells)}
  {''.join(cards)}
</svg>"""


def build_projects_svg(theme_name, resolved_projects):
    t = THEMES[theme_name]
    cards = []
    for idx, proj in enumerate(resolved_projects):
        px = 28 + idx * 266
        py = 56
        delay = round(0.2 + idx * 0.18, 2)
        desc_lines = wrap_text(proj["desc"], max_chars=33, max_lines=3)
        tspans = "".join(
            f'<tspan x="{px+16}" dy="{0 if i == 0 else 16}">{esc(line)}</tspan>'
            for i, line in enumerate(desc_lines)
        )
        cards.append(
            f'<g class="card" style="animation-delay:{delay}s">'
            f'<rect x="{px}" y="{py}" width="252" height="162" rx="10" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1.5"/>'
            f'<rect x="{px+16}" y="{py+18}" width="10" height="10" rx="2" fill="{t["accent"]}"/>'
            f'<text x="{px+34}" y="{py+27}" class="mono" font-size="11" font-weight="700" fill="{t["text"]}">{esc(proj["name"][:27])}</text>'
            f'<text x="{px+16}" y="{py+54}" class="mono" font-size="10.5" fill="{t["muted"]}">{tspans}</text>'
            f'<line x1="{px+16}" y1="{py+122}" x2="{px+236}" y2="{py+122}" stroke="{t["border"]}"/>'
            f'<text x="{px+16}" y="{py+144}" class="mono" font-size="10" fill="{t["accent"]}">{esc(proj["stack"])}</text>'
            f"</g>"
        )

    updated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return f"""<svg width="840" height="260" viewBox="0 0 840 260" xmlns="http://www.w3.org/2000/svg">
  <style>
    .mono {{ font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace; }}
    .card {{ opacity: 0; animation: rise 0.55s ease forwards; }}
    @keyframes rise {{
      from {{ opacity: 0; transform: translateY(8px); }}
      to {{ opacity: 1; transform: translateY(0); }}
    }}
  </style>
  <rect x="1" y="1" width="838" height="258" rx="12" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.5"/>
  <text x="28" y="34" class="mono" font-size="12.5" font-weight="700" fill="{t["accent"]}">&gt; gh repo list {esc(USERNAME)} --featured</text>
  {''.join(cards)}
  <text x="28" y="242" class="mono" font-size="10.5" fill="{t["muted"]}">$ git status: synced • Last auto-build: {esc(updated)}</text>
</svg>"""


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    stats = fetch_github_stats()
    resolved_projects = resolve_projects(stats["repo_nodes"])
    update_readme_links(resolved_projects)

    for theme in ("dark", "light"):
        with open(f"{OUTPUT_DIR}/hero-{theme}.svg", "w", encoding="utf-8") as f:
            f.write(build_hero_svg(theme))
        with open(f"{OUTPUT_DIR}/about-{theme}.svg", "w", encoding="utf-8") as f:
            f.write(build_about_stack_svg(theme))
        with open(f"{OUTPUT_DIR}/stats-{theme}.svg", "w", encoding="utf-8") as f:
            f.write(build_stats_svg(theme, stats))
        with open(f"{OUTPUT_DIR}/streak-{theme}.svg", "w", encoding="utf-8") as f:
            f.write(build_streak_svg(theme, stats))
        with open(f"{OUTPUT_DIR}/projects-{theme}.svg", "w", encoding="utf-8") as f:
            f.write(build_projects_svg(theme, resolved_projects))

    print("Generated all dark and light profile SVGs.")


if __name__ == "__main__":
    main()
