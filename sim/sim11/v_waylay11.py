# 11 v1.2.2 — 03 R-03-21: 검문 발각의 길목 검색 가산을 clamp 안에 두었을 때와 밖에 두었을 때 (난수 없음)
# 실행: python -X utf8 -I v_waylay11.py → out_waylay11.md
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from misc11 import p_gate, p_stay_cum, CHK_WAYLAY, CHK_WAYLAY_CAP, CHK_P_MIN, CHK_P_MAX

CASES = [  # 10.1 표의 G1 · G4 · G6 (v_misc11.py 와 같은 입력)
    ("G1 무명(명성 50·책략 60), 적 도시(수비 책략 70), 보통 모드", dict(node="CITY", fame=50, known=0, def_wit=70, my_wit=60)),
    ("G4 명장(명성 700·책략 80), 적 관문(수비 책략 60), 아는 사람 2, 잠행", dict(node="GATE", fame=700, known=2, def_wit=60, my_wit=80, stealth=True)),
    ("G6 G4 + 뇌물 150금, 청렴한 수비 지휘관이 거절", dict(node="GATE", fame=700, known=2, def_wit=60, my_wit=80, stealth=True, bribe=150, bribe_refused=True)),
]
out = ["# 11 v1.2.2 길목 검색 가산 (`v_waylay11.py`)\n",
       f"`CHK_WAYLAY` {CHK_WAYLAY}/명 · 상한 {CHK_WAYLAY_CAP}명, clamp {CHK_P_MIN}~{CHK_P_MAX}. 칸 = 진입 발각(괄호 = 5일 머묾 누적, 진입 때 인원 고정).\n",
       "| 장면 | 길목 0명 | 1명 | 2명 | 3명(상한 2명) | v1.2.1 식(clamp 밖) 2명 |", "|---|---|---|---|---|---|"]
for name, kw in CASES:
    cells = []
    for n in (0, 1, 2, 3):
        g = p_gate(waylay=n, **kw)
        cells.append(f"{g:.0%} ({p_stay_cum(g, 5):.0%})")
    outside = min(1.0, p_gate(**kw) + CHK_WAYLAY * 2)
    out.append(f"| {name} | " + " | ".join(cells) + f" | {outside:.0%} |")
text = "\n".join(out) + "\n"
open(os.path.join(HERE, "out_waylay11.md"), "w", encoding="utf-8").write(text)
print(text)
