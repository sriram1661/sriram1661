import os
import re
import html
import hashlib
import requests
from datetime import datetime, timezone

USERNAME = "sriram1661"
GITHUB_TOKEN = os.environ.get("GH_TOKEN", "")
OUTPUT_DIR = "assets"

# Set 'repo' to your exact GitHub repository names (without username/) for direct URL matching
PROJECTS = [
    {
        "keywords": ["rental", "property"],
        "name": "Rental & Property Management API",
        "repo": "rental-management",
        "desc": "Production backend with JWT auth, RBAC, and automated billing pipelines.",
        "stack": "FastAPI • PostgreSQL • Docker",
    },
    {
        "keywords": ["depression", "nlp", "mental"],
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

# Distinct colors for top 4 languages
LANG_PALETTE = ["#ff2a2a", "#f59e0b", "#7f1d1d", "#94a3b8"]

# Inline 16x16 SVG icon paths for each stack item
STACK_ICONS = {
    "Python": '<path d="M8 1.5c-2.8 0-2.6 1.2-2.6 1.2v1.3h2.7v.5H4.2S2 4.3 2 7.2s1.9 2.8 1.9 2.8h1.1V8.5s-.1-1.9 1.9-1.9h2.6s1.8 0 1.8-1.7V3.2S11.6 1.5 8 1.5zm-1.4 1a.45.45 0 1 1 0 .9.45.45 0 0 1 0-.9z"/><path d="M8 14.5c2.8 0 2.6-1.2 2.6-1.2v-1.3H7.9v-.5h3.9s2.2.2 2.2-2.7-1.9-2.8-1.9-2.8H11v1.5s.1 1.9-1.9 1.9H6.5s-1.8 0-1.8 1.7v1.7s-.3 1.7 3.3 1.7zm1.4-1a.45.45 0 1 1 0-.9.45.45 0 0 1 0 .9z" opacity="0.72"/>',
    "FastAPI": '<path d="M8 1.5a6.5 6.5 0 1 0 0 13 6.5 6.5 0 0 0 0-13zm-.4 3h2.8l-1.7 3h1.9L6.8 12l.7-3.5H5.7l1.9-4z"/>',
    "Django": '<rect x="2" y="2" width="12" height="12" rx="2.5" fill="none" stroke="currentColor" stroke-width="1.3"/><path d="M6.4 4.5v5.6c-.8.1-1.4-.2-1.4-.9 0-.8.5-1.2 1.2-1.2h.2V4.5H6.4zM8.8 6.8h1.1v3.6c0 1.1-.5 1.7-1.6 1.9l-.3-.8c.6-.2.8-.5.8-1.1V6.8zm0-1.8h1.1v1.1H8.8V5z"/>',
    "PostgreSQL": '<ellipse cx="8" cy="4.2" rx="4.8" ry="2" fill="none" stroke="currentColor" stroke-width="1.3"/><path d="M3.2 4.2v7.6c0 1.1 2.1 2 4.8 2s4.8-.9 4.8-2V4.2M3.2 8c0 1.1 2.1 2 4.8 2s4.8-.9 4.8-2" fill="none" stroke="currentColor" stroke-width="1.3"/>',
    "MySQL": '<path d="M2.5 11.2c2.2-1.5 3.6-4.2 4.6-6.7.8 2.2 1.9 3.6 3.5 3.8.8.1 1.6-.4 2.4-1.2l.5.6c-1 1-2 1.6-3.1 1.5-1.6-.2-2.6-1.2-3.4-2.8-.9 2.2-2.2 4.2-4 5.5l-.5-.7z"/>',
    "MongoDB": '<path d="M8 1.5s-3.5 3.6-3.5 7c0 2.3 1.4 4.1 3.1 4.6V14.5h.8v-1.4c1.7-.5 3.1-2.3 3.1-4.6 0-3.4-3.5-7-3.5-7zm0 10.6c-.2-2.8-.2-5.4 0-7.8.2 2.4.2 5 0 7.8z"/>',
    "Redis": '<polygon points="8,2 14,5 8,8 2,5"/><path d="M2 8l6 3 6-3M2 11l6 3 6-3" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linejoin="round"/>',
    "Elasticsearch": '<path d="M12.5 5.2H4.2a2.2 2.2 0 1 1 0-4.4h7.1a6.5 6.5 0 0 1 1.2 4.4z" opacity="0.8"/><rect x="2" y="6.8" width="12" height="2.4" rx="1.2"/><path d="M12.5 10.8H4.2a2.2 2.2 0 1 0 0 4.4h7.1a6.5 6.5 0 0 0 1.2-4.4z" opacity="0.8"/>',
    "Apache Kafka": '<circle cx="8" cy="8" r="2.2" fill="none" stroke="currentColor" stroke-width="1.3"/><circle cx="8" cy="2.6" r="1.3"/><circle cx="12.6" cy="5.3" r="1.3"/><circle cx="12.6" cy="10.7" r="1.3"/><path d="M8 5.8V3.9M9.9 6.9l1.6-.9M9.9 9.1l1.6.9" stroke="currentColor" stroke-width="1.2"/>',
    "Docker": '<path d="M2 8.2h12c-.2 2.8-2.2 4.8-5.5 4.8C4.4 13 2.4 11.2 2 8.2z"/><rect x="4" y="5.7" width="1.9" height="1.8"/><rect x="6.4" y="5.7" width="1.9" height="1.8"/><rect x="8.8" y="5.7" width="1.9" height="1.8"/><rect x="6.4" y="3.4" width="1.9" height="1.8"/>',
    "Kubernetes": '<polygon points="8,1.5 13.5,4.7 13.5,11.3 8,14.5 2.5,11.3 2.5,4.7" fill="none" stroke="currentColor" stroke-width="1.3"/><circle cx="8" cy="8" r="1.8"/><path d="M8 3.2v3M8 9.8v3M4.1 5.7l2.5 1.4M9.4 8.9l2.5 1.4M11.9 5.7l-2.5 1.4M6.6 8.9l-2.5 1.4" stroke="currentColor" stroke-width="1.1"/>',
    "Terraform": '<polygon points="2.5,2.5 5.8,4.4 5.8,8.1 2.5,6.2"/><polygon points="6.5,4.8 9.8,6.7 9.8,10.4 6.5,8.5"/><polygon points="10.5,4.8 13.5,3 13.5,6.7 10.5,8.5"/><polygon points="6.5,9.3 9.8,11.2 9.8,14.8 6.5,12.9"/>',
    "Linux": '<path d="M5.5 13.2h5l-.8-1.5c.8-1.1 1.2-2.7 1-4.3-.2-2-.9-3.9-2.7-3.9S5.5 5.4 5.3 7.4c-.2 1.6.2 3.2 1 4.3l-.8 1.5z" fill="none" stroke="currentColor" stroke-width="1.2"/><circle cx="7.1" cy="6.2" r=".6"/><circle cx="8.9" cy="6.2" r=".6"/><path d="M7.1 7.6c.6.4 1.2.4 1.8 0" fill="none" stroke="currentColor" stroke-width="1"/>',
    "AWS": '<path d="M4.2 9.2h7.6a2.3 2.3 0 0 0 .3-4.6A3.4 3.4 0 0 0 5.6 4a2.6 2.6 0 0 0-1.4 5.2z" fill="none" stroke="currentColor" stroke-width="1.2"/><path d="M3 11.4c2.8 1.9 7.2 1.9 10 0" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round"/>',
    "GCP": '<path d="M10.2 5.4a3 3 0 0 0-5.4 1.2A2.5 2.5 0 0 0 5.2 11.5h6.1a2.4 2.4 0 0 0-.1-4.8 2.8 2.8 0 0 0-1-1.3z" fill="none" stroke="currentColor" stroke-width="1.3"/>',
    "Azure": '<polygon points="8.6,2.2 3.2,12.5 6.4,12.5 9.2,7.1 11.1,10.8 8.2,10.8 7.3,12.5 13.3,12.5"/>',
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
            ("Python", 64.0, LANG_PALETTE[0]),
            ("SQL", 18.0, LANG_PALETTE[1]),
            ("Shell", 11.0, LANG_PALETTE[2]),
            ("Dockerfile", 7.0, LANG_PALETTE[3]),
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
        languages = [
            (name, round((size / total_bytes) * 100, 1), LANG_PALETTE[idx % len(LANG_PALETTE)])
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
    """Match exact repo name first, then keyword against repo name only."""
    resolved = []
    for proj in PROJECTS:
        item = dict(proj)
        item["url"] = f"https://github.com/{USERNAME}/{proj['repo']}"
        matched = None

        # 1. Exact repo name match
        for node in repo_nodes:
            if node["name"].lower() == proj["repo"].lower():
                matched = node
                break

        # 2. Keyword match against repo name only (prevents wrong matches from descriptions)
        if not matched:
            for node in repo_nodes:
                rname = node["name"].lower()
                if any(kw in rname for kw in proj["keywords"]):
                    matched = node
                    break

        if matched:
            item["repo"] = matched["name"]
            item["url"] = matched["url"]
            if matched.get("description"):
                item["desc"] = matched["description"]
        resolved.append(item)
    return resolved


def update_readme_project_links(resolved_projects):
    """Replace placeholder hrefs in README.md with the resolved repository URLs."""
    readme_path = "README.md"
    if not os.path.exists(readme_path):
        return
    with open(readme_path, "r", encoding="utf-8") as f:
        content = f.read()

    for idx, proj in enumerate(resolved_projects):
        pattern = rf'(<a\s+href=")[^"]*("(?:\s+[^>]*?)?>\s*<picture>\s*<source[^>]*project-{idx}-dark\.svg)'
        content = re.sub(pattern, rf'\1{proj["url"]}\2', content, flags=re.DOTALL)

    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(content)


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
        ("HEAD -> main", "Building scalable FastAPI & Django backends + DevOps", "Now"),
        ("feat(ml-dl)", "Applied NLP & CNN modeling: Depression Detection & Digit Recognition", "Projects"),
        ("work(prod)", "Product Engineer @ Codingmart Technologies — Microservices & Elasticsearch", "2022–2025"),
        ("edu(cs)", "B.E. Computer Science & Engineering — Kongu Engineering College", "2019–2023"),
    ]

    stack_items = [
        "Python", "FastAPI", "Django", "PostgreSQL",
        "MySQL", "MongoDB", "Redis", "Elasticsearch",
        "Apache Kafka", "Docker", "Kubernetes", "Terraform",
        "Linux", "AWS", "GCP", "Azure",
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
        col = i % 4
        row = i // 4
        px = 34 + col * 196
        py = 294 + row * 40
        delay = round(0.4 + i * 0.05, 2)
        icon_markup = STACK_ICONS.get(item, '<circle cx="8" cy="8" r="4"/>')
        pills.append(
            f'<g class="row" style="animation-delay:{delay}s">'
            f'<rect x="{px}" y="{py}" width="184" height="30" rx="6" fill="{t["card"]}" stroke="{t["border"]}"/>'
            f'<g transform="translate({px+11},{py+7})" fill="{t["accent"]}" color="{t["accent"]}">{icon_markup}</g>'
            f'<text x="{px+35}" y="{py+19.5}" class="mono" font-size="11.5" fill="{t["text"]}">{esc(item)}</text>'
            f"</g>"
        )

    return f"""<svg width="840" height="466" viewBox="0 0 840 466" xmlns="http://www.w3.org/2000/svg">
  <style>
    .mono {{ font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace; }}
    .row {{ opacity: 0; animation: slideIn 0.5s ease forwards; }}
    @keyframes slideIn {{
      from {{ opacity: 0; transform: translateX(-8px); }}
      to {{ opacity: 1; transform: translateX(0); }}
    }}
  </style>
  <rect x="1" y="1" width="838" height="464" rx="12" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.5"/>
  <text x="34" y="36" class="mono" font-size="13" font-weight="700" fill="{t["accent"]}">&gt; git log --graph --oneline --decorate</text>
  {''.join(log_nodes)}
  <line x1="34" y1="252" x2="806" y2="252" stroke="{t["border"]}" stroke-width="1"/>
  <text x="34" y="278" class="mono" font-size="13" font-weight="700" fill="{t["accent"]}">&gt; ls ~/stack | wc -l  <tspan fill="{t["muted"]}" font-weight="400">// {len(stack_items)} core technologies</tspan></text>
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


def build_projects_header_svg(theme_name):
    t = THEMES[theme_name]
    updated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return f"""<svg width="840" height="44" viewBox="0 0 840 44" xmlns="http://www.w3.org/2000/svg">
  <style>
    .mono {{ font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace; }}
  </style>
  <rect x="1" y="1" width="838" height="42" rx="10" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.5"/>
  <text x="24" y="26" class="mono" font-size="12.5" font-weight="700" fill="{t["accent"]}">&gt; gh repo list {esc(USERNAME)} --featured</text>
  <text x="816" y="26" text-anchor="end" class="mono" font-size="10.5" fill="{t["muted"]}">synced: {esc(updated)}</text>
</svg>"""


def build_single_project_svg(theme_name, proj, idx):
    t = THEMES[theme_name]
    delay = round(0.15 + idx * 0.16, 2)

    title_lines = wrap_text(proj["name"], max_chars=28, max_lines=2)
    title_tspans = "".join(
        f'<tspan x="35" dy="{0 if i == 0 else 15}">{esc(line)}</tspan>'
        for i, line in enumerate(title_lines)
    )

    # Shift description down when the title wraps to 2 lines
    desc_y = 74 if len(title_lines) > 1 else 58
    desc_lines = wrap_text(proj["desc"], max_chars=34, max_lines=3)
    desc_tspans = "".join(
        f'<tspan x="18" dy="{0 if i == 0 else 17}">{esc(line)}</tspan>'
        for i, line in enumerate(desc_lines)
    )

    return f"""<svg width="272" height="178" viewBox="0 0 272 178" xmlns="http://www.w3.org/2000/svg">
  <style>
    .mono {{ font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace; }}
    .card {{ opacity: 0; animation: rise 0.55s ease forwards; }}
    @keyframes rise {{
      from {{ opacity: 0; transform: translateY(6px); }}
      to {{ opacity: 1; transform: translateY(0); }}
    }}
  </style>
  <g class="card" style="animation-delay:{delay}s">
    <rect x="1" y="1" width="270" height="176" rx="10" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1.5"/>
    <rect x="18" y="20" width="10" height="10" rx="2" fill="{t["accent"]}"/>
    <text x="35" y="29" class="mono" font-size="11.5" font-weight="700" fill="{t["text"]}">{title_tspans}</text>
    <text x="18" y="{desc_y}" class="mono" font-size="10.5" fill="{t["muted"]}">{desc_tspans}</text>
    <line x1="18" y1="136" x2="254" y2="136" stroke="{t["border"]}"/>
    <text x="18" y="158" class="mono" font-size="10" fill="{t["accent"]}">{esc(proj["stack"])}</text>
    <text x="254" y="158" text-anchor="end" class="mono" font-size="10" fill="{t["muted"]}">↗</text>
  </g>
</svg>"""


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    stats = fetch_github_stats()
    resolved_projects = resolve_projects(stats["repo_nodes"])
    update_readme_project_links(resolved_projects)

    for theme in ("dark", "light"):
        with open(f"{OUTPUT_DIR}/hero-{theme}.svg", "w", encoding="utf-8") as f:
            f.write(build_hero_svg(theme))
        with open(f"{OUTPUT_DIR}/about-{theme}.svg", "w", encoding="utf-8") as f:
            f.write(build_about_stack_svg(theme))
        with open(f"{OUTPUT_DIR}/stats-{theme}.svg", "w", encoding="utf-8") as f:
            f.write(build_stats_svg(theme, stats))
        with open(f"{OUTPUT_DIR}/streak-{theme}.svg", "w", encoding="utf-8") as f:
            f.write(build_streak_svg(theme, stats))
        with open(f"{OUTPUT_DIR}/projects-header-{theme}.svg", "w", encoding="utf-8") as f:
            f.write(build_projects_header_svg(theme))
        for idx, proj in enumerate(resolved_projects):
            with open(f"{OUTPUT_DIR}/project-{idx}-{theme}.svg", "w", encoding="utf-8") as f:
                f.write(build_single_project_svg(theme, proj, idx))

    print("Generated all dark and light profile SVGs.")


if __name__ == "__main__":
    main()
