# 11 v1.1 4장 추가 검증: 공성 계략(수공·화공·교란), 지진, 성벽 잔존율 구간
import sys; sys.path.insert(0, ".")
from siege import *
def army(cat=4000, ram=3000, inf=18000, tower=0, L=80):
    def f():
        us = []
        if cat: us.append(AUnit("CATAPULT", cat, L=L - 5))
        if ram: us.append(AUnit("RAM", ram, L=L - 10))
        if tower: us.append(AUnit("TOWER", tower, L=L - 10))
        if inf: us.append(AUnit("INFANTRY", inf, L=L, valor=80))
        return us
    return f
C = lambda **kw: (lambda: City(**kw))
SUMMER, WINTER, SPRING = "SUMMER", "WINTER", "SPRING"   # 계절 보정은 misc11 SCH_F_SEASON
cases = [
 ("P1 기준 (강공)", C(), army(), "assault", {}),
 ("P11 P1 + 수공 (책략 85 대 60, 여름)", C(), army(), "assault", dict(schemes=[("FLOOD", 85, 60, SUMMER, 1, False)])),
 ("P2 기준 (포위 유지)", C(), army(), "blockade", {}),
 ("P12 P2 + 수공 (책략 85 대 60, 여름)", C(), army(), "blockade", dict(schemes=[("FLOOD", 85, 60, SUMMER, 1, False)])),
 ("P13 P2 + 수공 (책략 70 대 70, 겨울, 08 계기 SCH_F_EVENT +0.25)", C(), army(), "blockade", dict(schemes=[("FLOOD", 70, 70, WINTER, 1, True)])),
 ("P14 P2 + 수공 (책략 70 대 70, 겨울, 계기 없음)", C(), army(), "blockade", dict(schemes=[("FLOOD", 70, 70, WINTER, 1, False)])),
 ("P15 P2 + 화공 (책략 85 대 60)", C(), army(), "blockade", dict(schemes=[("FIRE", 85, 60, SPRING, 1, False)])),
 ("P16 P2 + 교란 (책략 85 대 60)", C(), army(), "blockade", dict(schemes=[("DISRUPT", 85, 60, SPRING, 1, False)])),
 ("P17 P1 + 1일째 지진 중 (성벽 −25%)", C(), army(), "assault", dict(quake=(1, 0.25))),
 ("P18 P1 + 1일째 지진 심 (성벽 −40%)", C(), army(), "assault", dict(quake=(1, 0.40))),
 ("P19 P3(보병만) + 1일째 지진 심", C(), army(0, 0, 25000), "assault", dict(quake=(1, 0.40))),
]
print("| 사례 | 함락률 | 평균 일수 | 공격측 손실 | 수비병 손실 | 계략 성공 횟수(판당) | 끝난 이유 |\n|---|---|---|---|---|---|---|")
for name, c, a, plan, kw in cases:
    r = run(c, a, plan, **kw)
    ns = sum(sum(len(v) for k, v in lg.items() if k != "band_days") for lg in r["logs"]) / len(r["logs"])
    why = ", ".join(f"{k} {v:.0%}" for k, v in sorted(r['why'].items(), key=lambda x: -x[1]) if v >= 0.005)
    print(f"| {name} | {r['fall']:.0%} | {r['days']:.0f} | {r['att_loss']:.0%} | {r['def_loss']:.0%} | {ns:.1f} | {why} |")

print("\n성벽 잔존율 구간 (경계 75% · 50% · 25%) — P1 강공에서 구간에 처음 들어간 날 (평균, 도달한 판만)\n")
print("| 구간 | 이름 | 도달한 판 | 평균 도달 일 |\n|---|---|---|---|")
r = run(C(), army(), "assault")
names = {1: "손상 (75% 미만)", 2: "크게 손상 (50% 미만)", 3: "붕괴 직전 (25% 미만)"}
for b in (1, 2, 3):
    ds = [d for lg in r["logs"] for (bb, d) in lg["band_days"] if bb == b]
    print(f"| {b} | {names[b]} | {len(ds)/len(r['logs']):.0%} | {sum(ds)/max(1,len(ds)):.1f} |")


cases2 = [
 ("P20 P1 + 화공 (책략 85 대 60)", C(), army(), "assault", dict(schemes=[("FIRE", 85, 60, SPRING, 1, False)])),
 ("P21 P1 + 교란 (책략 85 대 60)", C(), army(), "assault", dict(schemes=[("DISRUPT", 85, 60, SPRING, 1, False)])),
]
print("\n| 사례 (강공 보조) | 함락률 | 평균 일수 | 공격측 손실 | 수비병 손실 | 계략 성공 횟수(판당) |\n|---|---|---|---|---|---|")
for name, c, a, plan, kw in cases2:
    r = run(c, a, plan, **kw)
    ns = sum(sum(len(v) for k, v in lg.items() if k != "band_days") for lg in r["logs"]) / len(r["logs"])
    print(f"| {name} | {r['fall']:.0%} | {r['days']:.0f} | {r['att_loss']:.0%} | {r['def_loss']:.0%} | {ns:.1f} |")

# 성벽 구간 경계 후보 비교 (P1 강공 · P3 보병만 강공)
import siege as _S
print("\n성벽 구간 경계 후보 비교 — 구간별 처음 들어간 평균 일 (도달한 판 비율)\n")
print("| 후보 경계 | 사례 | 구간 1 | 구간 2 | 구간 3 |\n|---|---|---|---|---|")
for cand in ((0.80, 0.60, 0.30), (0.75, 0.50, 0.25), (0.66, 0.33, 0.10)):
    _S.WALL_BANDS = cand
    for nm, a in (("P1 강공", army()), ("P3 보병만", army(0, 0, 25000))):
        r = run(C(), a, "assault")
        cells = []
        for b in (1, 2, 3):
            ds = [d for lg in r["logs"] for (bb, d) in lg["band_days"] if bb == b]
            cells.append(f"{sum(ds)/max(1,len(ds)):.1f}일 ({len(ds)/len(r['logs']):.0%})" if ds else "— (0%)")
        print(f"| {' · '.join(str(int(c*100)) for c in cand)} | {nm} | " + " | ".join(cells) + " |")
_S.WALL_BANDS = (0.75, 0.50, 0.25)
