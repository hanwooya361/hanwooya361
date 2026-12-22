"""GitHub 기여 기록으로 별자리 스타일 통계 SVG(stats.svg)를 만든다.

GitHub Actions에서 매일 실행: GITHUB_TOKEN, USERNAME 환경변수 필요.
로컬 미리보기: python scripts/gen_stats.py --demo out.svg
"""
import json, os, sys, random, urllib.request
from datetime import date, timedelta

FONT = "Pretendard, 'Apple SD Gothic Neo', 'Malgun Gothic', 'Noto Sans KR', 'Noto Sans CJK KR', sans-serif"
QUERY = """query($login:String!){user(login:$login){contributionsCollection{
contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""


def fetch(login, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    cal = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return [[(d["date"], d["contributionCount"]) for d in w["contributionDays"]] for w in cal["weeks"]]


def demo():
    rnd = random.Random(7)
    start = date.today() - timedelta(days=date.today().weekday() + 1 + 52 * 7)
    weeks = []
    for w in range(53):
        weeks.append([((start + timedelta(days=w * 7 + d)).isoformat(),
                       0 if w < 30 or rnd.random() < .35 else rnd.choice([1, 2, 4, 7, 12, 20])) for d in range(7)])
    return weeks


def streaks(days):
    today = date.today().isoformat()
    cur = best = run = 0
    for d, c in days:
        run = run + 1 if c else 0
        best = max(best, run)
    # 오늘 아직 기여가 없으면 어제까지 이어진 연속 기록을 현재 기록으로 본다
    seq = [c for d, c in days if d <= today]
    if seq and seq[-1] == 0:
        seq = seq[:-1]
    for c in reversed(seq):
        if not c:
            break
        cur += 1
    return cur, best


def lerp(a, b, t):
    a, b = int(a[1:], 16), int(b[1:], 16)
    ch = [round(((a >> s) & 255) * (1 - t) + ((b >> s) & 255) * t) for s in (16, 8, 0)]
    return "#%02x%02x%02x" % tuple(ch)


def render(weeks):
    days = [d for w in weeks for d in w]
    total = sum(c for _, c in days)
    cur, best = streaks(days)
    active = sum(1 for _, c in days if c)
    peak_d, peak_c = max(days, key=lambda x: x[1])
    W, H = 900, 330
    cell, x0, y0 = 15.4, 46, 150
    dots, months, last_m = [], [], None
    n = len(weeks)
    for wi, w in enumerate(weeks):
        col = lerp("#8ff6ff", "#d9a8ff", wi / max(n - 1, 1))
        for di, (d, c) in enumerate(w):
            cx, cy = x0 + wi * cell, y0 + di * cell
            if c == 0:
                dots.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="1.3" fill="#ffffff" opacity=".13"/>')
            else:
                lv = 1 if c < 3 else 2 if c < 6 else 3 if c < 10 else 4
                r = [0, 2.6, 3.6, 4.6, 5.6][lv]
                glow = f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 2.2:.1f}" fill="{col}" opacity=".18" filter="url(#b)"/>' if lv >= 3 else ""
                dots.append(f'{glow}<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{col}" opacity="{.45 + lv * .13:.2f}"/>')
        m = w[0][0][5:7]
        if m != last_m:
            if last_m is not None:
                months.append(f'<text x="{x0 + wi * cell - 4:.1f}" y="{y0 - 16}" font-size="11" fill="#8b949e">{int(m)}월</text>')
            last_m = m
    stats = [("최근 1년 기여", f"{total:,}"), ("현재 연속", f"{cur}일"), ("최장 연속", f"{best}일"), ("기여한 날", f"{active}일")]
    blocks = "".join(
        f'<text x="{46 + i * 212}" y="62" font-size="12" font-weight="700" fill="#8b949e" letter-spacing="2">{k}</text>'
        f'<text x="{46 + i * 212}" y="100" font-size="32" font-weight="800" fill="url(#ac)">{v}</text>'
        for i, (k, v) in enumerate(stats)
    )
    rnd = random.Random(3)
    stars = "".join(f'<circle cx="{rnd.uniform(0, W):.0f}" cy="{rnd.uniform(0, H):.0f}" r="{rnd.choice([.5, .8, 1])}" fill="#fff" opacity="{rnd.uniform(.1, .4):.2f}"/>' for _ in range(40))
    pd = date.fromisoformat(peak_d)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#0b1026"/><stop offset="1" stop-color="#05070f"/></linearGradient>
<linearGradient id="ac" x1="0" y1="0" x2="1" y2="0"><stop stop-color="#8ff6ff"/><stop offset=".5" stop-color="#ffffff"/><stop offset="1" stop-color="#d9a8ff"/></linearGradient>
<filter id="b" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="2.5"/></filter>
<clipPath id="c"><rect width="{W}" height="{H}" rx="18"/></clipPath>
</defs>
<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="url(#bg)"/>{stars}</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="17.5" fill="none" stroke="#ffffff" stroke-opacity=".08"/>
{blocks}
{"".join(months)}
{"".join(dots)}
<text x="46" y="{H - 24}" font-size="12" fill="#8b949e">가장 많이 기여한 날 · {pd.year}.{pd.month:02d}.{pd.day:02d} ({peak_c}회)</text>
<text x="{W - 46}" y="{H - 24}" font-size="12" fill="#8b949e" text-anchor="end">최근 1년 · 매일 자동 갱신</text>
</svg>
'''


if __name__ == "__main__":
    if sys.argv[1:2] == ["--demo"]:
        open(sys.argv[2], "w", encoding="utf-8").write(render(demo()))
    else:
        out = sys.argv[1] if len(sys.argv) > 1 else "dist/stats.svg"
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        open(out, "w", encoding="utf-8").write(render(fetch(os.environ["USERNAME"], os.environ["GITHUB_TOKEN"])))
    print("ok")
