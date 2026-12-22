"""최근 1년 기여 잔디를 파란 톤으로 그리고, 빛이 왼쪽에서 오른쪽으로 훑고 지나가는 애니메이션 SVG를 만든다.

GitHub Actions에서 매일 실행: GITHUB_TOKEN, USERNAME 환경변수 필요.
사용: python scripts/gen_grid.py dist/contrib-grid.svg
"""
import json, os, sys, urllib.request
from datetime import date

FONT = "-apple-system, 'Segoe UI', 'Noto Sans KR', sans-serif"
QUERY = """query($login:String!){user(login:$login){contributionsCollection{
contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""
COLORS = ["#161b22", "#0e2a5c", "#1a4fb0", "#2f80ed", "#8ab4ff"]


def fetch(login, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    cal = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [[(d["date"], d["contributionCount"]) for d in w["contributionDays"]] for w in cal["weeks"]]
    return cal["totalContributions"], weeks


def level(c):
    return 0 if c == 0 else 1 if c < 3 else 2 if c < 6 else 3 if c < 10 else 4


def render(total, weeks):
    cell, gap = 12, 3
    step = cell + gap
    x0, y0 = 36, 46
    n = len(weeks)
    W = x0 * 2 + n * step - gap
    H = y0 + 7 * step - gap + 34
    sweep = 4.0  # 한 번 훑는 데 걸리는 시간(초)
    rects, months, last = [], [], None
    for wi, w in enumerate(weeks):
        delay = wi / n * sweep
        for di, (d, c) in enumerate(w):
            lv = level(c)
            cls = "on" if lv else "off"
            rects.append(
                f'<rect class="{cls}" x="{x0 + wi * step}" y="{y0 + di * step}" width="{cell}" height="{cell}" rx="3" '
                f'fill="{COLORS[lv]}" style="animation-delay:{delay:.2f}s"/>'
            )
        m = int(w[0][0][5:7])
        if m != last:
            if last is not None:
                months.append(f'<text x="{x0 + wi * step}" y="{y0 - 10}">{date(2000, m, 1):%b}</text>')
            last = m
    legend_x = W - x0 - 5 * step - 60
    legend = "".join(
        f'<rect x="{legend_x + 34 + i * step}" y="{H - 24}" width="{cell}" height="{cell}" rx="3" fill="{c}"/>'
        for i, c in enumerate(COLORS)
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">
<style>
text {{ font-size: 11px; fill: #8b949e; }}
.on {{ animation: shine 6s ease-in-out infinite; }}
.off {{ animation: dim 6s ease-in-out infinite; }}
@keyframes shine {{ 0%, 100% {{ opacity: .85; }} 8% {{ opacity: 1; filter: brightness(1.9); }} 22% {{ opacity: .85; filter: none; }} }}
@keyframes dim {{ 0%, 100% {{ opacity: 1; }} 8% {{ opacity: .4; }} 22% {{ opacity: 1; }} }}
</style>
<rect width="{W}" height="{H}" rx="12" fill="#0d1117"/>
<text x="{x0}" y="22" style="font-size:13px;fill:#c9d1d9;font-weight:600">{total:,} contributions in the last year</text>
{"".join(months)}
{"".join(rects)}
<text x="{legend_x}" y="{H - 14}">Less</text>{legend}<text x="{legend_x + 34 + 5 * step + 4}" y="{H - 14}">More</text>
</svg>
'''


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "dist/contrib-grid.svg"
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    total, weeks = fetch(os.environ["USERNAME"], os.environ["GITHUB_TOKEN"])
    open(out, "w", encoding="utf-8").write(render(total, weeks))
    print("ok", total)
