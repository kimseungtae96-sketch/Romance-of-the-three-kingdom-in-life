# 11 v1.2.2 — X09 · 04 N24: PER_GIFT_STIPEND_MONTHS 후보 비교
# 대상 재물 기준 = max(개인 재물, 월 봉록 × N) (04 v0.2.4 5.9). 예물 항 = PER_W_GIFT · min(1, 예물 / 기준) — 내용 묶음(02 6.4, 상한 밖)
# 실행: python -X utf8 -I v_gift11.py → out_gift11.md (난수 없음)
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import judge12 as J

SALARY = [20, 28, 38, 50, 65, 85, 110, 140, 180]      # 12 v0.2.4 PER_SALARY (금/월, 등급 0~8)
GIFT_UNIT = {"S": 20, "M": 60, "L": 150, "XL": 400}   # 12 GIFT_UNIT
CITY_TAX = 1000                                       # 12: 중형 도시 월 세수 약 1,000
CANDS = (3, 6, 12)
RANKS = (0, 2, 4, 6, 8)
TAU, BAND = 0.24, 0.5
# 개인 재물: 봉록에서 생활비를 빼고 모은 돈의 가정 — 0(가난), 봉록 6개월분(보통)
WEALTH = {"가난(0)": lambda r: 0, "보통(봉록 6개월분)": lambda r: SALARY[r] * 6}


def gift_term(gift, rank, n, wealth):
    base = max(wealth, SALARY[rank] * n)
    return J.PER_W["GIFT"] * min(1.0, gift / base) if base > 0 else J.PER_W["GIFT"]


out = ["# 11 v1.2.2 예물 재물 기준 `PER_GIFT_STIPEND_MONTHS` 후보 (`v_gift11.py`)\n",
       "12 v0.2.4 `PER_SALARY`·`GIFT_UNIT`·중형 도시 월 세수 1,000금 기준. 예물 항 최대 +0.15(`PER_W_GIFT`), 내용 묶음이라 설득 상한을 받지 않는다.\n"]

out += ["## A. 예물 항을 다 받는 데 드는 금(개인 재물 0인 관리) — 괄호 = 중형 도시 월 세수 대비\n",
        "| 등급 (월 봉록) | " + " | ".join(f"N = {n}" for n in CANDS) + " |", "|---|" + "---|" * len(CANDS)]
for r in RANKS:
    out.append(f"| {r}등급 ({SALARY[r]}금) | " + " | ".join(f"{SALARY[r] * n:,}금 ({SALARY[r] * n / CITY_TAX:.0%})" for n in CANDS) + " |")
out.append("")

for wname, wf in WEALTH.items():
    out += [f"## B. `GIFT_UNIT` 예물 한 번의 효용 — 개인 재물 {wname}\n",
            "칸 = 예물 항 효용(최대 0.15). `max` = 다 받음.\n",
            "| 등급 | 예물 | " + " | ".join(f"N = {n}" for n in CANDS) + " |", "|---|---|" + "---|" * len(CANDS)]
    for r in RANKS:
        for g in ("M", "L", "XL"):
            cells = []
            for n in CANDS:
                v = gift_term(GIFT_UNIT[g], r, n, wf(r))
                cells.append("max" if v >= J.PER_W["GIFT"] - 1e-9 else f"{v:.3f}")
            out.append(f"| {r}등급 | {g} {GIFT_UNIT[g]}금 | " + " | ".join(cells) + " |")
    out.append("")

# C. 요약 지표: GIFT_UNIT 중 '다 받는' 첫 등급, 반반 대상 수락 확률 변화 (R10 타 세력 장수 +2등급 제시 장면에 예물 L 을 더함)
out += ["## C. 요약 — 개인 재물 0, 반반 대상의 수락 확률 (장면: 타 세력 장수, 인망 60 권유자, 군주 명성 400, 1회 방문, 제시 등급 차 0)\n",
        "등급 차 0이라 R10보다 어렵다. 예물 없음과 L(150금)·XL(400금) 예물의 차이.\n",
        "| 대상 등급 | 예물 없음 | " + " | ".join(f"L · N={n}" for n in CANDS) + " | " + " | ".join(f"XL · N={n}" for n in CANDS) + " |",
        "|---|---|" + "---|" * (2 * len(CANDS))]
for r in RANKS:
    t = J.r02_terms(charm=60, lord_fame=400, visits=1)
    base = J.react_add(t, J.SWAY_R02)
    cells = [f"{J.p_react(base, TAU, BAND):.0%}"]
    for g in ("L", "XL"):
        for n in CANDS:
            cells.append(f"{J.p_react(base + gift_term(GIFT_UNIT[g], r, n, 0), TAU, BAND):.0%}")
    out.append(f"| {r}등급 | " + " | ".join(cells) + " |")
out.append("")

text = "\n".join(out) + "\n"
open(os.path.join(HERE, "out_gift11.md"), "w", encoding="utf-8").write(text)
print(text)
