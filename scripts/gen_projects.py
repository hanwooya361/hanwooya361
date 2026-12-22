"""프로젝트 카드 SVG 생성 (assets/project-*.svg). 내용을 바꾸면 이 파일을 고치고 다시 실행."""
from pathlib import Path
from html import escape
import random

OUT = Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(exist_ok=True)
FONT = "Pretendard, 'Apple SD Gothic Neo', 'Malgun Gothic', 'Noto Sans KR', 'Noto Sans CJK KR', sans-serif"

PROJECTS = [
    dict(
        slug="parkon", no="01", name="PARK-ON", tag="GRADUATION PROJECT",
        title="스마트 아파트 주차 관리 시스템",
        meta="졸업작품 · 4인 · 2025.07 – 2026.06",
        role=["입구 카메라 · AI 인식 모듈", "차단기 제어 (Arduino)", "YOLOv8 모델 학습"],
        big="fail-safe", big_label=["서버 장애 시에도 차단기 닫힘 유지", "실패 사유까지 통과 기록에 저장"],
        tech=["Python", "YOLOv8", "OpenCV", "EasyOCR", "FastAPI", "Raspberry Pi", "Arduino"],
        accent=("#8ff6ff", "#4f9dff"),
    ),
    dict(
        slug="wms", no="02", name="WMS", tag="REGULAR PROJECT 1",
        title="식품 창고 관리 시스템",
        meta="국비 1차 정규 프로젝트 · 4인 · 2026.09 – 2026.10",
        role=["입고 등록 → 검수 → 적재", "적치 추천 (Best Fit)", "입출고 공통 엑셀 모듈"],
        big="10 → 1", big_label=["20명 동시 적재에서", "중복 적재 성공 건수 (k6)"],
        tech=["Java", "Spring Boot", "JPA", "MySQL", "Flyway", "React", "k6"],
        accent=("#a9c8ff", "#2f80ed"),
    ),
    dict(
        slug="ddip", no="03", name="DDIP", tag="REGULAR PROJECT 2",
        title="띱 · 로봇 배달 주문 · 배차 플랫폼",
        meta="국비 2차 정규 프로젝트 · 5인 · 2026.11.24 – 2026.12.28",
        role=["선착순 쿠폰 (Redis Lua)", "ETA 보정 (EWMA)", "Redis 장바구니 · SSE 주문 추적"],
        big="5.4×", big_label=["1,000명 동시 요청에서", "품절 응답 단축 · 초과 발급 0 (k6)"],
        tech=["Java", "Spring Boot", "Redis", "MySQL", "SSE", "FCM", "Flutter", "k6"],
        accent=("#d9a8ff", "#7b61ff"),
    ),
]

W, H = 900, 300


def text_w(s, size):
    # 대략적인 폭 계산 (한글 1em, 그 외 0.58em)
    return sum(size * (1.0 if ord(c) > 0x2E80 else 0.55) for c in s)


def card(p):
    a1, a2 = p["accent"]
    rnd = random.Random(p["slug"])
    stars = "".join(
        f'<circle cx="{rnd.uniform(0, W):.1f}" cy="{rnd.uniform(0, H):.1f}" r="{rnd.choice([0.6, 0.8, 1.1, 1.4])}" '
        f'fill="#fff" opacity="{rnd.uniform(.15, .6):.2f}"/>'
        for _ in range(70)
    )
    role = "".join(
        f'<text x="40" y="{196 + i * 26}" font-size="13" fill="{a1}">▸</text>'
        f'<text x="58" y="{196 + i * 26}" font-size="15" fill="#c9d1d9">{escape(r)}</text>'
        for i, r in enumerate(p["role"])
    )
    x = 40
    pills = []
    for t in p["tech"]:
        w = text_w(t, 12) + 22
        pills.append(
            f'<rect x="{x:.1f}" y="262" width="{w:.1f}" height="22" rx="11" fill="#ffffff" fill-opacity=".06" stroke="{a1}" stroke-opacity=".35"/>'
            f'<text x="{x + w / 2:.1f}" y="277.5" font-size="12" fill="#e6edf3" text-anchor="middle">{escape(t)}</text>'
        )
        x += w + 8
    big_lines = "".join(
        f'<text x="836" y="{204 + i * 22}" font-size="14" fill="#8b949e" text-anchor="end">{escape(l)}</text>'
        for i, l in enumerate(p["big_label"])
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#0b1026"/><stop offset="1" stop-color="#05070f"/></linearGradient>
<linearGradient id="ac" x1="0" y1="0" x2="1" y2="0"><stop stop-color="{a1}"/><stop offset="1" stop-color="{a2}"/></linearGradient>
<radialGradient id="glow" cx="1" cy="0.2" r="0.7"><stop stop-color="{a2}" stop-opacity=".35"/><stop offset="1" stop-color="{a2}" stop-opacity="0"/></radialGradient>
<clipPath id="c"><rect width="{W}" height="{H}" rx="18"/></clipPath>
</defs>
<g clip-path="url(#c)">
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<rect width="{W}" height="{H}" fill="url(#glow)"/>
{stars}
<rect x="0" y="0" width="6" height="{H}" fill="url(#ac)"/>
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="17.5" fill="none" stroke="#ffffff" stroke-opacity=".08"/>
<text x="40" y="58" font-size="13" font-weight="700" fill="{a1}" letter-spacing="3">{p["no"]}  ·  {p["tag"]}</text>
<text x="40" y="106" font-size="42" font-weight="800" fill="url(#ac)">{escape(p["name"])}</text>
<text x="40" y="138" font-size="19" font-weight="700" fill="#f0f6fc">{escape(p["title"])}</text>
<text x="40" y="164" font-size="14" fill="#8b949e">{escape(p["meta"])}</text>
{role}
<line x1="560" y1="70" x2="560" y2="240" stroke="#ffffff" stroke-opacity=".08"/>
<text x="836" y="58" font-size="12" font-weight="700" fill="#8b949e" letter-spacing="3" text-anchor="end">KEY RESULT</text>
<text x="836" y="168" font-size="{58 if len(p["big"]) < 7 else 46}" font-weight="800" fill="url(#ac)" text-anchor="end">{escape(p["big"])}</text>
{big_lines}
{"".join(pills)}
</svg>
'''


for p in PROJECTS:
    (OUT / f"project-{p['slug']}.svg").write_text(card(p), encoding="utf-8")
    print("wrote", p["slug"])
