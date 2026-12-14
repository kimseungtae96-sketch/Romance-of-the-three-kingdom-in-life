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
cases = [
 ("P1 중성(성벽 1500·성문 600·수비 8천·지휘 70), 공격 2.5만(발석 4천·파문 3천·보병 1.8만, 지휘 80), 강공", C(), army(), "assault"),
 ("P2 같은 성, 같은 군, 포위 유지", C(), army(), "blockade"),
 ("P3 같은 성, 보병만 2.5만, 강공", C(), army(0, 0, 25000), "assault"),
 ("P4 같은 성, 공격 1.2만(발석 2천·파문 2천·보병 8천), 강공", C(), army(2000, 2000, 8000), "assault"),
 ("P5 대성(성벽 2000·성문 800·수비 1.5만), 공격 4만(발석 6천·파문 4천·보병 3만), 강공", C(size="L", garrison=15000), army(6000, 4000, 30000), "assault"),
 ("P6 소성(성벽 1000·수비 3천·지휘 60), 공격 1.5만(보병만), 강공", C(size="S", garrison=3000, L=60), army(0, 0, 15000), "assault"),
 ("P7 중성, 수비 지휘관 의리 90·용맹 80, 포위 유지", C(fid=90, cour=80), army(), "blockade"),
 ("P8 중성, 수비 지휘관 의리 30·신중 80, 포위 유지", C(fid=30, cour=40, prud=80), army(), "blockade"),
 ("P9 P1 + 수비 석벽수(성벽 피해 ×0.8)", C(wall_taken=0.8), army(), "assault"),
 ("P10 P1 + 등성루 3천 추가", C(), army(4000, 3000, 18000, tower=3000), "assault"),
]
print("| 사례 | 함락률 | 평균 일수 | 공격측 손실률 | 수비병 손실률 | 함락 사유 |\n|---|---|---|---|---|---|")
for name, c, a, plan in cases:
    r = run(c, a, plan)
    why = ", ".join(f"{k} {v:.0%}" for k, v in sorted(r['why'].items(), key=lambda x: -x[1]))
    print(f"| {name} | {r['fall']:.0%} | {r['days']:.0f} | {r['att_loss']:.0%} | {r['def_loss']:.0%} | {why} |")
