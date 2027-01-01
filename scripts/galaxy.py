"""Build self-contained solar system SVGs from public GitHub data."""

from base64 import b64encode
from collections import Counter
from typing import NamedTuple
from html import escape
import json
import math
from pathlib import Path
import random
import subprocess

from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]


class Project(NamedTuple):
    title: str
    slug: str
    repo: str | None
    category: str
    description: tuple[str, str]
    stack: str


FEATURED = [
    Project(
        "Camp Inspection",
        "camp",
        None,
        "Field operations",
        ("Inspectors can retry a failed save", "without duplicating a report."),
        "React · Express · MongoDB",
    ),
    Project(
        "Draw Together",
        "draw",
        "Draw-Together",
        "Real-time collaboration",
        ("Undo a sketch edit without erasing", "a teammate’s changes."),
        "Next.js · WebSockets · PostgreSQL",
    ),
    Project(
        "Developers Hub",
        "hub",
        "dev-hub",
        "Community Q&A",
        ("Votes and post age rank questions", "for developers in Nepal."),
        "React · Node.js · MongoDB",
    ),
    Project(
        "Dynamic Authorization",
        "auth",
        "dynamic-authorization-system",
        "API permissions",
        ("Grant read access to a tax record", "without allowing edits or deletion."),
        "ASP.NET Core · Dapper · SQL Server",
    ),
]
ASSETS = ROOT / "assets"
OUTPUT = ASSETS / "solar"
FONT = b64encode((ASSETS / "fonts/space-grotesk.woff2").read_bytes()).decode()
PORTRAIT = b64encode((ASSETS / "avatar.png").read_bytes()).decode()
GOLD = "#ffd066"
WHITE = "#e7eef9"
MUTED = "#a7b9d4"
PALETTE = {
    "JavaScript": ("#f5df52", "JS"),
    "TypeScript": ("#3885e1", "TS"),
    "C#": ("#7653df", "C#"),
    "Java": ("#c47b23", "Java"),
    "CSS": ("#ac8ac8", "CSS"),
    "HTML": ("#ed784f", "HTML"),
    "SCSS": ("#d46f9c", "Sass"),
    "Python": ("#4a90c8", "Py"),
}


def text(x, y, value, size=16, color=WHITE, weight=500, anchor="start", spacing=0):
    return (
        f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
        f'font-weight="{weight}" text-anchor="{anchor}" letter-spacing="{spacing}">{escape(str(value))}</text>'
    )


def caption(value, x=38, y=51):
    return text(x, y, value, 14, GOLD, 700, spacing=2.4)


def circle(x, y, r, fill, opacity=1):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" opacity="{opacity}"/>'


def rect(x, y, w, h, fill, r=4):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"/>'


def avatar(x, y, r):
    return (
        circle(x, y, r + 4, GOLD)
        + f'<image x="{x-r}" y="{y-r}" width="{2*r}" height="{2*r}" href="data:image/png;base64,{PORTRAIT}"/>'
    )


def panel(name, title, body, height, width=932, css="", hero=False):
    rng = random.Random(name)
    stars = []
    for i in range(126 if hero else int(width * height / 9800)):
        star = circle(
            rng.randrange(width),
            rng.randrange(height),
            rng.choice([0.65, 1, 1.4]),
            "#dfebff",
            rng.choice([0.25, 0.48, 0.72]),
        )
        if hero and i % 3 == 0:
            star = f'<g class="spark" style="animation-delay:-{i%17*.3}s">{star}</g>'
        stars.append(star)
    sky = "#03070e" if hero else "url(#sky)"
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img">
<title>{escape(title)}</title>
<style>
@font-face{{font-family:"Space Grotesk Variable";font-weight:300 700;src:url(data:font/woff2;base64,{FONT}) format("woff2")}}
text{{font-family:"Space Grotesk Variable",Arial,sans-serif;font-synthesis:none;text-rendering:geometricPrecision}}
</style>
<defs>
<linearGradient id="sky" x2=".65" y2="1"><stop stop-color="#0c1222"/><stop offset="1" stop-color="#030711"/></linearGradient>
<radialGradient id="sun"><stop stop-color="#ffca5c" stop-opacity=".53"/><stop offset="1" stop-color="#ffc055" stop-opacity="0"/></radialGradient>
<radialGradient id="shade" cx=".28" cy=".18" r=".84"><stop stop-color="white" stop-opacity=".3"/><stop offset=".44" stop-color="white" stop-opacity="0"/><stop offset="1" stop-color="#010625" stop-opacity=".27"/></radialGradient>
<clipPath id="frame">{rect(0,0,width,height,"white",20)}</clipPath>
</defs>
<g clip-path="url(#frame)">
{rect(0,0,width,height,sky,20)}
{''.join(stars)}
{body}
</g>
</svg>
"""
    if css:
        ElementTree.fromstring(svg)
        (OUTPUT / f"{name}-static.svg").write_text(svg)
        svg = svg.replace(
            "</style>",
            "\n@media(prefers-reduced-motion:no-preference){\n" + css + "\n}\n</style>",
        )
    ElementTree.fromstring(svg)
    (OUTPUT / f"{name}.svg").write_text(svg)


def icon(lang, x, y, size):
    color, short = PALETTE.get(lang, ("#73a1c7", lang[:2]))
    ink = "#171928" if lang == "JavaScript" else "#fff"
    if lang in ("JavaScript", "TypeScript"):
        tile = rect(-12, -12, 24, 24, ink, 3) + text(
            10, 9, short, 14, color, 800, "end", -0.6
        )
    elif lang == "Java":
        tile = '<path d="M-4 1C-14 -6 5 -6 1 -15 M2 1Q-2 -3 8 -8 M-9 3Q0 6 8 3L6 10Q0 13 -6 10ZM8 4Q16 3 9 9M-10 13Q0 16 10 13" fill="none" stroke="white" stroke-width="1.6" stroke-linecap="round"/>'
    elif lang == "CSS":
        tile = (
            '<path fill="white" d="M-11 -12H11L9 10L0 13L-9 10Z"/><path fill="none" stroke="'
            + color
            + '" stroke-width="3" d="M-7 -7H6L5 -1H-5M5 -1L4 6L0 7L-4 6L-5 3"/>'
        )
    else:
        tile = text(0, 5, short, 14 if len(short) < 4 else 10, ink, 750, "middle")
    return f'<g transform="translate({x} {y}) scale({size/32:.3f})">{tile}</g>'


# Ellipse radii, initial phase, seconds per revolution and disc radius.
# All paths return to their starting positions at 144 seconds.
ORBITS = [
    (138, 78, 12, 18, 27),
    (199, 111, 329, 24, 18),
    (252, 130, 234, 36, 16),
    (309, 156, 72, 48, 16),
    (366, 182, 224, 72, 15),
]
CYCLE = 144
COMETS = [(77, 206), (177, -282), (219, 694)]
DISTANCE = 1464
DURATION = 16


def comet_x(start, seconds):
    return (start + 360 + DISTANCE * seconds / DURATION) % DISTANCE - 360


def label_motion(labels, names, mobile):
    """Precompute visibility for crossing labels. SVG images cannot run scripts."""
    samples = CYCLE * 10
    visible = [[] for _ in labels + names]
    for frame in range(samples):
        t = frame / 10
        discs = [(466, 286, 41)]
        boxes = []
        for rx, ry, phase, period, r in ORBITS[: len(labels)]:
            a = math.radians(phase - 360 * t / period)
            discs.append((466 + rx * math.cos(a), 286 + ry * math.sin(a), r))
        for i, label in enumerate(labels + names):
            if i < len(labels):
                x, y, r = discs[i + 1]
                y += r + 10
                half = len(label) * (5.9 if mobile else 4.25)
            else:
                start_y, start_x = COMETS[i - len(labels)]
                head = comet_x(start_x, t)
                half = len(label) * (5.4 if mobile else 3.9)
                x, y = head + 10 + half, start_y + 0.124 * head - 10
            h = 10 if mobile else 8
            clear = all(
                abs(x - cx) > half + radius + 6 or abs(y - cy) > h + radius + 4
                for j, (cx, cy, radius) in enumerate(discs)
                if j != i + 1
            )
            clear = clear and all(
                abs(x - bx) > half + bw + 8 or abs(y - by) > 2 * h + 4
                for bx, by, bw in boxes
            )
            visible[i].append(clear)
            if clear:
                boxes.append((x, y, half))
    rules = []
    for i, flags in enumerate(visible):
        # Pad the hidden intervals to fade before contact, including at loop boundaries.
        opacity = [
            min(
                [1]
                + [
                    max(0, (abs(j) - 1) / 2)
                    for j in range(-2, 3)
                    if not flags[(f + j) % samples]
                ]
            )
            for f in range(samples)
        ]
        stops = [
            f"{100*f/samples:.4f}%{{opacity:{opacity[f%samples]}}}"
            for f in range(samples + 1)
            if f in (0, samples)
            or opacity[f - 1] != opacity[f]
            or opacity[f] != opacity[(f + 1) % samples]
        ]
        if len(stops) > 2:
            rules.append(
                f"@keyframes show{i}{{{''.join(stops)}}}.label{i}{{animation:show{i} {CYCLE}s linear infinite}}"
            )
    return "\n".join(rules), [int(flags[0]) for flags in visible]


def planet(index, lang, label, opacity, mobile):
    radius, height, phase, period, size = ORBITS[index]
    depth = height / radius
    color = PALETTE.get(lang, ("#73a1c7",))[0]
    # Invert the orbit transform so the planet and its label remain upright.
    return (
        f'<g transform="scale(1 {depth:.7f})" style="--period:{period}s">'
        f'<g class="orbit"><g transform="rotate({phase}) translate({radius} 0) rotate({-phase})">'
        f'<g class="upright"><g transform="scale(1 {1/depth:.7f})">'
        + circle(0, 0, size, color)
        + circle(0, 0, size, "url(#shade)")
        + icon(lang, 0, 0, size * 1.4)
        + f'<g class="label{index}" opacity="{opacity}">'
        + text(0, size + 15, label, 19 if mobile else 14, WHITE, 580, "middle")
        + "</g></g></g></g></g></g>"
    )


def solar_system(repos, ranked, mobile=False):
    recent = sorted(
        (r for r in repos if r["name"] != "abhishek1025" and r["pushedAt"]),
        key=lambda r: r["pushedAt"],
        reverse=True,
    )[:3]
    names = [r["name"][:20] + ("…" if len(r["name"]) > 20 else "") for r in recent]
    labels = [f"{lang} {share:.0%}" for lang, share in ranked[:5]]
    fades, initial = label_motion(labels, names, mobile)
    parts = [
        text(
            26,
            35,
            "SOLAR SYSTEM  ·  @ABHISHEK1025",
            21 if mobile else 14,
            WHITE,
            560,
            spacing=1.65,
        ),
        '<g transform="translate(466 286)">',
        circle(0, 0, 102, "url(#sun)"),
    ]
    for rx, ry, *_ in ORBITS[: len(labels)]:
        parts.append(
            f'<ellipse rx="{rx}" ry="{ry}" fill="none" stroke="#8291b2" stroke-opacity=".27" stroke-dasharray="2 7"/>'
        )
    parts.append("</g>")
    for i, name in enumerate(names):
        y, start = COMETS[i]
        elapsed = (start + 360) * DURATION / DISTANCE
        idx = len(labels) + i
        parts.append(
            f'<g transform="translate(0 {y})"><g class="comet" style="animation-delay:-{elapsed:.6f}s;transform:translate({start}px,{start*.124:.2f}px)">'
            '<path d="M-96 -25L0 -1V1Z" fill="#f3f6ff" opacity=".8"/>'
            + circle(0, 0, 3.4, "white")
            + f'<g class="label{idx}" opacity="{initial[idx]}">'
            + text(10, -5, name, 17 if mobile else 13, WHITE, 500)
            + "</g></g></g>"
        )
    parts.extend(['<g transform="translate(466 286)">', avatar(0, 0, 37)])
    for i, (lang, _) in enumerate(ranked[:5]):
        parts.append(planet(i, lang, labels[i], initial[i], mobile))
    parts.append("</g>")
    parts.append(
        text(
            906,
            531,
            "Planets = languages   ·   Comets = recent pushes",
            19 if mobile else 13,
            MUTED,
            500,
            "end",
        )
    )
    css = f"""
@keyframes turn{{to{{transform:rotate(-360deg)}}}}
@keyframes cross{{from{{transform:translate(-360px,-44.64px)}}to{{transform:translate({DISTANCE-360}px,{(DISTANCE-360)*.124}px)}}}}
@keyframes twinkle{{50%{{opacity:.3}}}}
.orbit,.upright{{transform-origin:0 0;animation:turn var(--period) linear infinite}}
.upright{{animation-direction:reverse}}
.comet{{animation:cross {DURATION}s linear infinite}}
.spark{{animation:twinkle 5s ease-in-out infinite}}
"""
    panel(
        "system-mobile" if mobile else "system",
        "Abhishek’s solar system · " + ", ".join(labels),
        "".join(parts),
        550,
        css=css + fades,
        hero=True,
    )


def profile(user, repos):
    stats = [
        f"{user['followers']['totalCount']} followers",
        f"{len(repos)} public repositories",
    ]
    stars = sum(r["stargazerCount"] for r in repos)
    if stars:
        stats.append(f"{stars} stars")
    body = caption("THE SUN") + text(
        38, 109, "Abhishek Shrestha", 36, WHITE, 660, spacing=-1.1
    )
    body += text(
        38, 150, "Software Developer   ·   Melbourne, Australia", 20, "#ced9e9", 450
    )
    body += text(38, 198, "   ·   ".join(stats), 16, MUTED) + avatar(800, 122, 67)
    panel(
        "profile",
        "Abhishek Shrestha · Software Developer · Melbourne, Australia",
        body,
        244,
    )

    compact = caption("THE SUN", 26, 34)
    compact += text(26, 75, "Abhishek Shrestha", 26, WHITE, 650, spacing=-0.8)
    compact += text(26, 105, "Software Developer · Melbourne, AU", 15, "#ced9e9", 480)
    compact += text(26, 141, " · ".join(stats), 14, MUTED) + avatar(390, 85, 44)
    panel("profile-mobile", "Abhishek Shrestha · Software Developer", compact, 168, 460)


def project_card(i, project, repos):
    repo = repos.get(project.repo)
    edges = repo["languages"]["edges"] if repo else []
    lang = edges[0]["node"]["name"] if edges else "JavaScript"
    color = PALETTE.get(lang, ("#73a1c7",))[0]
    body = caption(f"MOON  0{i+1}", 28, 43)
    body += f'<g transform="translate(406 39)">{circle(0,0,11,color)}{circle(0,0,11,"url(#shade)")}<ellipse class="ring" rx="19" ry="5" fill="none" stroke="#c2d1f2" stroke-width="1.3" opacity=".8"/></g>'
    body += text(28, 87, project.title, 23, WHITE, 625, spacing=-0.45)
    for j, line in enumerate(project.description):
        body += text(28, 118 + j * 22, line, 17, "#c4cfe1", 410)
    body += (
        rect(28, 174, 21, 21, color, 5)
        + icon(lang, 38.5, 184.5, 19)
        + text(59, 190, project.stack, 15, MUTED, 550)
    )
    panel(
        project.slug,
        project.title + " · " + " ".join(project.description),
        body,
        220,
        460,
        f"""@keyframes tilt{{from{{transform:rotate(-24deg)}}to{{transform:rotate(18deg)}}}}
.ring{{animation:tilt 5s ease-in-out -{i}s infinite alternate}}""",
    )


def stack(ranked, mobile=False):
    width = 500 if mobile else 932
    left = 184 if mobile else 248
    length = width - left - (94 if mobile else 122)
    body = caption("PLANETS")
    for i, (lang, share) in enumerate(ranked[:5]):
        y = 107 + i * 40
        color = PALETTE.get(lang, ("#73a1c7",))[0]
        body += rect(38, y - 13, 25, 25, color, 5) + icon(lang, 50.5, y, 23)
        body += text(75, y + 6, lang, 17, WHITE, 620) + rect(
            left, y - 8, length, 16, "#202531", 8
        )
        body += rect(left, y - 8, round(length * share / ranked[0][1], 2), 16, color, 8)
        body += text(width - 38, y + 6, f"{share:.0%}", 17, MUTED, 600, "end")
    panel(
        "planets-mobile" if mobile else "planets",
        "Language shares by bytes · "
        + ", ".join(f"{k} {v:.0%}" for k, v in ranked[:5]),
        body,
        311,
        width,
    )


def activity(calendar):
    weeks = calendar["weeks"]
    body = caption("ORBIT LOG   ·   26 WEEKS")
    streak = longest = active = 0
    for week in weeks:
        for day in week["contributionDays"]:
            n = day["contributionCount"]
            streak = streak + 1 if n else 0
            longest = max(streak, longest)
            active += bool(n)
    for col, week in enumerate(weeks[-26:]):
        for row, day in enumerate(week["contributionDays"]):
            n = day["contributionCount"]
            color = ["#171e2c", "#273976", "#455aca", "#8091ff", GOLD][min(n, 4)]
            body += rect(38 + col * 18, 88 + row * 18, 15, 15, color, 3)
    rows = [
        ("ACTIVE DAYS", active),
        ("LONGEST STREAK", f"{longest} days"),
        ("CONTRIBUTIONS", calendar["totalContributions"]),
    ]
    compact = body + text(38, 248, "PAST 12 MONTHS", 14, MUTED, 600, spacing=1.4)
    for i, (label, value) in enumerate(rows):
        compact += text(38 + 163 * i, 289, label, 13, MUTED, 620) + text(
            38 + 163 * i, 321, value, 25, WHITE, 730
        )
        body += text(567, 52 + 72 * i, label, 13, MUTED, 620, spacing=1.6) + text(
            567, 83 + 72 * i, value, 25, WHITE, 730
        )
    panel(
        "orbit-log-mobile", "26 weeks of activity and annual stats", compact, 352, 542
    )
    body += text(38, 241, "Daily contributions", 14, MUTED) + text(
        567, 260, "Past 12 months", 14, MUTED
    )
    panel(
        "orbit-log",
        "26-week activity · "
        + str(calendar["totalContributions"])
        + " contributions in the past year",
        body,
        289,
    )


def build(pages):
    user = pages[0]["data"]["user"]
    repos = [
        repo for page in pages for repo in page["data"]["user"]["repositories"]["nodes"]
    ]
    counts = Counter()
    for repo in repos:
        for edge in repo["languages"]["edges"]:
            counts[edge["node"]["name"]] += edge["size"]
    total = sum(counts.values())
    if not total:
        raise ValueError("GitHub returned no language data")
    ranked = [(k, v / total) for k, v in counts.most_common()]
    OUTPUT.mkdir(exist_ok=True)
    solar_system(repos, ranked)
    solar_system(repos, ranked, mobile=True)
    profile(user, repos)
    by_name = {r["name"]: r for r in repos}
    for i, project in enumerate(FEATURED):
        project_card(i, project, by_name)
    stack(ranked)
    stack(ranked, mobile=True)
    activity(user["contributionsCollection"]["contributionCalendar"])


if __name__ == "__main__":
    data = subprocess.check_output(
        [
            "gh",
            "api",
            "graphql",
            "--paginate",
            "--slurp",
            "-F",
            "query=@scripts/profile.graphql",
        ],
        cwd=ROOT,
    )
    build(json.loads(data))
