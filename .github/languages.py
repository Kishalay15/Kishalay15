"""Render public, non-fork repository language bytes for the profile."""
import json
import subprocess
from collections import Counter
from html import escape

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

total = sum(totals.values())
if not total:
    raise ValueError("No public language data returned")
print('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 158" width="840" height="158" font-family="monospace" font-size="16" fill="#ebdbb2">')
print('<rect width="840" height="158" fill="#0d1117"/>')
print('<text y="19" fill="#8ec07c" font-weight="bold"><tspan fill="#fe8019">❯ </tspan>cat ~/stats/language-share.txt</text>')
for i, (name, size) in enumerate(totals.most_common(8)):
    x, y = (i % 2) * 435, 53 + 31 * (i // 2)
    percent = size * 100 / total
    label = escape(name.replace("Jupyter Notebook", "Jupyter"))
    print(f'<text x="{x}" y="{y}">{label}</text>')
    for j in range(max(1, round(min(percent / 3, 16)))):
        print(f'<path fill="#8ec07c" d="M{x + 165 + j * 10} {y - 3}l2 -6h8l-2 6z"/>')
    print(f'<text x="{x + 399}" y="{y}" text-anchor="end">{percent:.2f}%</text>')
print("</svg>")
