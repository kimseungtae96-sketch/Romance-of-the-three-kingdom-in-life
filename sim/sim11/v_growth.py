import sys; sys.path.insert(0, ".")
from growth import *
print("검증 A: 06 3.9 재현 (행정 50·잠재 80, 연 250, 06 나이 배율)")
for gt in ("EARLY", "STANDARD", "LATE"):
    print(gt, career(50, 80, gt, lambda a: 250))
print("\n검증 A2 (v1.1): 06 v0.2 3.9 첫 표 재현 (행정 50·잠재 80, 연 250, 11 나이 배율)")
for gt in ("EARLY", "STANDARD", "LATE"):
    print(gt, career(50, 80, gt, lambda a: 250, table=AGE_11))
print("\n검증 B: 성장형 간 차이 — 06 값 vs 11 확정값 (행정 50·잠재 85, 연 250)")
print("| 성장형 | 값 | 20 | 25 | 30 | 40 | 50 | 60 | 70 |\n|---|---|---|---|---|---|---|---|---|")
for gt in ("EARLY", "STANDARD", "LATE"):
    for nm, t in (("06", AGE_06), ("11", AGE_11)):
        r = career(50, 85, gt, lambda a: 250, table=t)
        print(f"| {gt} | {nm} | " + " | ".join(str(r[k]) for k in (20, 25, 30, 40, 50, 60, 70)) + " |")
# 전투 경험
def battle_exp_06(n, days, win): return n * 25 * (win * 1.0 + (1 - win) * 0.5)
def battle_exp_11(n, days, win, scale=25): return n * scale * (1 + 0.15 * min(days, 10)) * (win * 1.0 + (1 - win) * 0.5)
print("\n검증 C: 부대장 지휘 성장 (지휘 55·잠재 88, 보통형, 18세 시작, 연 4회 전투·평균 9일·승률 60%, 단련 없음)")
print("| 전투 경험 규칙 | 연 경험(나이 배율 전) | 20 | 25 | 30 | 40 | 50 | 60 | 70 |\n|---|---|---|---|---|---|---|---|---|")
for nm, f in (("06 그대로 (전투 1회 = 대 25)", lambda: battle_exp_06(4, 9, 0.6)), ("11 확정 (대 25 × 교전 일수 배율)", lambda: battle_exp_11(4, 9, 0.6)),
              ("11 확정, 4회 중 1회는 대규모(특대 60)", lambda: battle_exp_11(3, 9, 0.6) + battle_exp_11(1, 9, 0.6, 60))):
    y = f(); r = career(55, 88, "STANDARD", lambda a, y=y: y, kind="command")
    print(f"| {nm} | {y:.0f} | " + " | ".join(str(r[k]) for k in (20, 25, 30, 40, 50, 60, 70)) + " |")
print("\n검증 D: 재능 차이 (행정 50·잠재 85, 보통형, 연 250)")
for t in (70, 100, 130):
    print(t, career(50, 85, "STANDARD", lambda a: 250, talent=t))
