# 11 v1.2.2 — 00 C19: 공성 검증의 "성내 군량 90일분(가정)"을 12 v0.2.4 값으로 다시 본다
# 성내 군량 일수 = 도시 군량 / (수비 병력 / 30 × EC_SIEGE_FOOD_MULT 1.5) = 군량 × 20 / 수비 병력 (12 4.3)
# 실행: python -X utf8 -I v_food11.py → out_food11.md (사례당 2,000판, 시드 5 — v_siege.py 와 같은 시드)
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from siege import *

def army(cat=4000, ram=3000, inf=18000, L=80):
    def f():
        us = []
        if cat: us.append(AUnit("CATAPULT", cat, L=L - 5))
        if ram: us.append(AUnit("RAM", ram, L=L - 10))
        if inf: us.append(AUnit("INFANTRY", inf, L=L, valor=80))
        return us
    return f

C = lambda **kw: (lambda: City(**kw))
days_of = lambda food, troops: food * 20 / troops

out = ["# 11 v1.2.2 성내 군량 일수 (`v_food11.py`)\n",
       "## A. 12 v0.2.4 값으로 환산한 성내 군량 일수 (수비 병력 기준)\n",
       "| 근거 (12) | 도시 군량 | 수비 병력 | 농성 일수 |", "|---|---|---|---|"]
rows = [("중형 초기 군량 하한 · 초기 병력 상한", 60000, 15000), ("중형 초기 하한 · 4.7 수비 8천", 60000, 8000),
        ("중형 초기 가운데(10.5만) · 4.7 수비 8천", 105000, 8000), ("중형 초기 상한 · 4.7 수비 8천", 150000, 8000),
        ("12 6.1 C1 중형 1년차(12.7만 · 1.08만)", 127092, 10831), ("12 6.1 C2 소형 5년차(3.2만 · 5천)", 32409, 5000),
        ("12 G10 경계: 군량 1개월분(주둔 소비 기준)", 8000, 8000)]
for name, food, g in rows:
    out.append(f"| {name} | {food:,} | {g:,} | {days_of(food, g):.0f}일 |")
out.append("")
out.append("- 12 G10(평시 군량 1개월 미만 도시 ≤ 10%) 경계의 도시는 농성 일수가 20일이다(평시 1개월분 = 병사 1명당 군량 1, 농성 소비 1.5배).\n")

CANDS = (20, 60, 90, 150, 230, 375)
cases = [("P1 강공", {}, "assault"), ("P2 포위 유지", {}, "blockade"),
         ("P7 포위 유지 · 의리 90 용맹 80", dict(fid=90, cour=80), "blockade"),
         ("P8 포위 유지 · 의리 30 신중 80", dict(fid=30, cour=40, prud=80), "blockade")]
out += ["## B. 4.7 사례를 성내 군량 일수만 바꿔 다시 돌림 (maxday 400, 2,000판)\n",
        "칸 = 함락률 · 평균 일수 · 군량이 바닥난 뒤 항복한 판의 비율(항복 시점 군량 ≤ 0). 90 = v1.2.1 4.7 표.\n",
        "| 사례 | " + " | ".join(f"{d}일분" for d in CANDS) + " |", "|---|" + "---|" * len(CANDS)]
for name, ckw, plan in cases:
    cells = []
    for fd in CANDS:
        rng = random.Random(5); fell = 0; dsum = 0; starved = 0; n = 2000
        for _ in range(n):
            c = City(food_days=fd, **ckw); us = army()()
            ok, d, why, _ = siege(c, us, plan, rng, maxday=400)
            fell += ok; dsum += d; starved += ok and c.food <= 0
        cells.append(f"{fell / n:.0%} · {dsum / n:.0f}일 · {starved / n:.0%}")
    out.append(f"| {name} | " + " | ".join(cells) + " |")
out.append("")

# 재현 확인: 90일분 · maxday 200 은 v1.2.1 4.7 표와 같아야 한다
r = run(C(fid=90, cour=80), army(), "blockade")
out.append(f"재현 확인 — P7(90일분, maxday 200, run()): 함락 {r['fall']:.0%} · 평균 {r['days']:.0f}일 (4.7 표: 100% · 90일)")
r = run(C(), army(), "blockade")
out.append(f"재현 확인 — P2(90일분, maxday 200, run()): 함락 {r['fall']:.0%} · 평균 {r['days']:.0f}일 (4.7 표: 100% · 68일)\n")

text = "\n".join(out) + "\n"
open(os.path.join(HERE, "out_food11.md"), "w", encoding="utf-8").write(text)
print(text)
