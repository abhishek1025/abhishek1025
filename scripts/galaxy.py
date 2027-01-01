"""Regenerate the profile chart from public GitHub metadata using the GitHub CLI."""
from collections import Counter
from html import escape
import json
from pathlib import Path
import subprocess
from xml.etree import ElementTree

OUTPUT = Path(__file__).resolve().parents[1] / "assets" / "repositories.svg"


def repositories():
    result = subprocess.run(
        ["gh", "api", "--paginate", "--slurp",
         "users/abhishek1025/repos?type=owner&per_page=100"],
        stdout=subprocess.PIPE, check=True, text=True,
    )
    return [repo for page in json.loads(result.stdout) for repo in page
            if not repo["private"] and not repo["fork"]]


def render(repos):
    if not repos:
        raise ValueError("No repositories returned, keeping the previous chart")
    counts = Counter(repo["language"] or "Unclassified" for repo in repos)
    rows = sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))
    if len(rows) > 6:
        rows = rows[:5] + [("Other", sum(n for _, n in rows[5:]))]
    colors = ["#d7fa52", "#a2dbba", "#ffc885", "#a4caff", "#c6afe9", "#96ada4"]
    summary = ", ".join(f"{escape(lang)} {n}" for lang, n in rows)
    parts = [f"""<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="300" viewBox="0 0 1000 300" role="img" aria-labelledby="title">
<title id="title">{len(repos)} public non-fork repositories by primary language. {summary}</title>
<style>
@keyframes orbit {{to {{transform:rotate(360deg)}}}}
@media(prefers-reduced-motion:no-preference) {{.orbit {{animation:orbit 16s linear infinite}}}}
</style>
<rect width="1000" height="300" fill="#0b201c"/>
<g transform="translate(176 150)">
<circle r="118" fill="none" stroke="#49705e" stroke-dasharray="2 6"/>
<g class="orbit"><path fill="#fffbd8" d="M0 -134Q1 -119 12 -118Q1 -117 0 -102Q-1 -117 -12 -118Q-1 -119 0 -134"/></g>
<g text-anchor="middle" fill="#faf9f5"><text y="11" font-family="Georgia,serif" font-size="75">{len(repos)}</text>
<text y="46" font-family="monospace" font-size="19" letter-spacing="2">REPOS</text></g>
</g>
<g font-family="Helvetica,Arial,sans-serif" font-size="34" fill="#faf9f5">"""]
    offset = 0
    for i, (language, count) in enumerate(rows):
        share = 100 * count / len(repos)
        y = 150 + (i - (len(rows) - 1) / 2) * 41
        width = 344 * count / rows[0][1]
        label = escape(language)
        fit = ' textLength="209" lengthAdjust="spacingAndGlyphs"' if len(language) > 12 else ''
        parts.append(f"""<circle cx="176" cy="150" r="98" pathLength="100" fill="none" stroke="{colors[i]}" stroke-width="10" stroke-dasharray="{max(.01, share - .4):.3f} 100" stroke-dashoffset="{-offset:.3f}" transform="rotate(-90 176 150)"/>
<g transform="translate(330 {y})">
<text y="11"{fit}>{label}</text>
<rect x="222" y="-5" width="344" height="10" rx="5" fill="#29473c"/>
<rect x="222" y="-5" width="{width:.2f}" height="10" rx="5" fill="{colors[i]}"/>
<text x="630" y="11" text-anchor="end" font-family="monospace">{count}</text></g>""")
        offset += share
    parts.append("</g></svg>\n")
    return "\n".join(parts)


def static_version(path):
    # Embedded SVGs can ignore the host page's reduced-motion preference.
    svg = path.read_text(encoding="utf-8")
    start, end = svg.index("<style>"), svg.index("</style>") + len("</style>")
    path.with_stem(path.stem + "-static").write_text(svg[:start] + svg[end:], encoding="utf-8")


if __name__ == "__main__":
    svg = render(repositories())
    ElementTree.fromstring(svg)
    OUTPUT.write_text(svg, encoding="utf-8")
    static_version(OUTPUT)
    static_version(OUTPUT.with_name("melbourne.svg"))
