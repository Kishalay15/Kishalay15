"""Render public, non-fork repository language bytes for the profile."""
import json
import os
import subprocess
import sys
from collections import Counter
from html import escape

THEMES = {
    "dark": {
        "bg": "#0d1117",
        "fg": "#ebdbb2",
        "accent": "#8ec07c",
        "prompt": "#fe8019",
    },
    "light": {
        "bg": "#ffffff",
        "fg": "#3c3836",
        "accent": "#427b58",
        "prompt": "#af3a03",
    },
}


def render_svg(totals, theme_name="dark"):
    t = THEMES[theme_name]
    total = sum(totals.values())
    if not total:
        raise ValueError("No public language data returned")
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 158" width="840" height="158" font-family="monospace" font-size="16" fill="{t["fg"]}">',
        f'<rect width="840" height="158" fill="{t["bg"]}"/>',
        f'<text y="19" fill="{t["accent"]}" font-weight="bold"><tspan fill="{t["prompt"]}">❯ </tspan>cat ~/stats/language-share.txt</text>',
    ]
    for i, (name, size) in enumerate(totals.most_common(8)):
        x, y = (i % 2) * 435, 53 + 31 * (i // 2)
        percent = size * 100 / total
        label = escape(name.replace("Jupyter Notebook", "Jupyter"))
        lines.append(f'<text x="{x}" y="{y}">{label}</text>')
        for j in range(max(1, round(min(percent / 3, 16)))):
            lines.append(f'<path fill="{t["accent"]}" d="M{x + 165 + j * 10} {y - 3}l2 -6h8l-2 6z"/>')
        lines.append(f'<text x="{x + 399}" y="{y}" text-anchor="end">{percent:.2f}%</text>')
    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def fetch_totals():
    query = """
query($cursor: String) {
  user(login: "Kishalay15") {
    repositories(first: 100, after: $cursor, privacy: PUBLIC,
                 ownerAffiliations: OWNER, isFork: false) {
      nodes { languages(first: 100) { edges { size node { name } } } }
      pageInfo { hasNextPage endCursor }
    }
  }
}
"""
    totals = Counter()
    args = ["gh", "api", "graphql", "-f", "query=" + query]
    while True:
        repos = json.loads(subprocess.check_output(args))["data"]["user"]["repositories"]
        for repo in repos["nodes"]:
            for edge in repo["languages"]["edges"]:
                totals[edge["node"]["name"]] += edge["size"]
        if not repos["pageInfo"]["hasNextPage"]:
            break
        args = args[:5] + ["-f", "cursor=" + repos["pageInfo"]["endCursor"]]
    return totals


def main():
    totals = fetch_totals()
    if len(sys.argv) == 3 and sys.argv[1] == "--out-dir":
        out_dir = sys.argv[2]
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "languages.svg"), "w", encoding="utf-8") as f:
            f.write(render_svg(totals, "dark"))
        with open(os.path.join(out_dir, "languages-light.svg"), "w", encoding="utf-8") as f:
            f.write(render_svg(totals, "light"))
    elif len(sys.argv) == 2 and sys.argv[1] == "--light":
        sys.stdout.write(render_svg(totals, "light"))
    else:
        sys.stdout.write(render_svg(totals, "dark"))


if __name__ == "__main__":
    main()
