import sys; sys.path.insert(0, ".")
from fate import *
cases = [
 ("무용 40, 궤멸, 평지", dict(valor=40)),
 ("무용 60, 궤멸, 평지", dict(valor=60)),
 ("무용 80, 궤멸, 평지", dict(valor=80)),
 ("무용 95, 궤멸, 평지", dict(valor=95)),
 ("무용 60, 궤멸, 산지, 적 기병 없음", dict(valor=60, terrain="MOUNTAIN")),
 ("무용 60, 궤멸, 평지, 적 기병", dict(valor=60, enemy_cav=True)),
 ("무용 80 + 명마(+0.15), 평지, 적 기병", dict(valor=80, horse=0.15, enemy_cav=True)),
 ("무용 90 + 만군중(+0.25), 평지, 적 기병", dict(valor=90, trait=0.25, enemy_cav=True)),
 ("무용 60, 승자 '사로잡아라'", dict(valor=60, policy="CAPTURE")),
 ("무용 60, 승자 '베어라'", dict(valor=60, policy="SLAY")),
 ("무용 60, 용맹 90·의리 90 (끝까지 저항)", dict(valor=60, courage=90, fidelity=90)),
 ("무용 60, 함락 (포위 유지 중)", dict(valor=60, kind="FALL", terrain="CITY", siege="BLOCKADE")),
 ("무용 60, 시가전 궤멸", dict(valor=60, kind="STREET", terrain="CITY", siege="SIEGE")),
 ("무용 60, 화공 궤멸, 숲", dict(valor=60, kind="FIRE", terrain="FOREST")),
 ("무용 60, 중상 상태로 궤멸", dict(valor=60, injury="SERIOUS")),
 ("무용 60, 함락, 탈출로 없음 (v1.1)", dict(valor=60, kind="FALL", terrain="CITY", siege="BLOCKADE", no_exit=True)),
 ("무용 90, 함락, 탈출로 없음 (v1.1)", dict(valor=90, kind="FALL", terrain="CITY", siege="BLOCKADE", no_exit=True)),
]
print("| 사례 | 탈출 | 중상 탈출 | 포획 | 전사 |\n|---|---|---|---|---|")
for name, kw in cases:
    r = run(**kw)
    print(f"| {name} | {r['ESCAPE']:.0%} | {r['ESCAPE_WOUNDED']:.0%} | {r['CAPTURED']:.0%} | {r['KILLED']:.1%} |")

# 한 번 패전했을 때 전사 확률 = P(궤멸 | 패배) × P(전사 | 궤멸). P(궤멸 | 패배)는 out_field.md·out_retreat.md
print("\n| 패전 한 번의 전사 확률 (무용 60, 평지) | 패배 중 궤멸 비율 | 궤멸 시 전사율 | 곱 |\n|---|---|---|---|")
k = run(valor=60)["KILLED"]
for name, pd in [("대등, 끝까지 싸움 (R1 15% ÷ 패배 51%)", 0.29), ("열세, 끝까지 싸움 (R2 33% ÷ 94%, R3 34% ÷ 99%)", 0.35), ("대등, 사기 40 아래면 퇴각 (R1 1% ÷ 63%)", 0.02), ("열세, 사기 40 아래면 퇴각 (R3 7% ÷ 100%)", 0.07)]:
    print(f"| {name} | {pd:.0%} | {k:.1%} | {pd * k:.1%} |")
