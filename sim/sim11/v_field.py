# 야전 사례 검증 — 11 문서 3.12 표의 출처
import sys, math
sys.path.insert(0, ".")
from field import *

def U_(cmd, troops, policy=None, **kw):
    def f():
        u = Unit(cmd, troops, **kw); u.policy = policy; return u
    return f

def line(name, r):
    print(f"| {name} | {r['win']:.0%} | {r['lose']:.0%} | {r['draw']:.0%} | {r['days']:.1f} | {r['lossA']:.0%} | {r['lossB']:.0%} | {r['destroyed']:.0%} |")

CASES = [
 ("F1 지휘 90 대 60, 보병 1만:1만, 평지", U_(90, 10000), U_(60, 10000), {}),
 ("F2 지휘 70 대 70, 보병 1만:1만, 평지", U_(70, 10000), U_(70, 10000), {}),
 ("F3 지휘 80 대 70, 보병 1만:1만, 평지", U_(80, 10000), U_(70, 10000), {}),
 ("F4 지휘 70 1만 대 70 2만, 평지", U_(70, 10000), U_(70, 20000), {}),
 ("F5 지휘 90 1만 대 60 1.5만, 평지", U_(90, 10000), U_(60, 15000), {}),
 ("F6 지휘 90 1만 대 60 2만, 평지", U_(90, 10000), U_(60, 20000), {}),
 ("F7 보병 3천(견수 위주) 대 보병 2만, 잔도", U_(70, 3000, w={"ASSAULT": 3, "HOLD": 7}, form="RING"), U_(70, 20000), dict(terrain="MOUNTAIN", frontage="VERY_NARROW")),
 ("F7b 같음, 공격측 적응형(어제 수에 대응)", U_(70, 3000, w={"ASSAULT": 3, "HOLD": 7}, form="RING"), U_(70, 20000, policy="adapt"), dict(terrain="MOUNTAIN", frontage="VERY_NARROW")),
 ("F8 보병 3천(견수 위주) 대 궁병 2만, 잔도", U_(70, 3000, w={"ASSAULT": 4, "HOLD": 6}), U_(70, 20000, troop="ARCHER"), dict(terrain="MOUNTAIN", frontage="VERY_NARROW")),
 ("F9 보병 5천 대 보병 2만, 산길(좁음)", U_(70, 5000), U_(70, 20000), dict(terrain="MOUNTAIN", frontage="NARROW")),
 ("F10 지휘 70·책략 80 대 70·60", U_(70, 10000, wit=80), U_(70, 10000, wit=60), {}),
 ("F10b 적응형 대 무작위, 지휘·책략 같음", U_(70, 10000, policy="adapt"), U_(70, 10000), {}),
 ("F11 지휘 60·책략 90 대 80·50", U_(60, 10000, wit=90), U_(80, 10000, wit=50), {}),
 ("F12 적성 정통(3) 대 보통(1), 지휘 70", U_(70, 10000, apt=3), U_(70, 10000, apt=1), {}),
 ("F13 훈련 90·사기 90 대 훈련 40·사기 60", U_(70, 10000, training=90, morale=90), U_(70, 10000, training=40, morale=60), {}),
 ("F14 battle.attack 중(×1.10)", U_(70, 10000, trait_atk=1.10), U_(70, 10000), {}),
 ("F15 지휘 70 + 부장 지휘 90 대 지휘 70", U_(70, 10000, deps=(90,)), U_(70, 10000), {}),
 ("F16 기병 1만 대 보병 1만, 평지", U_(70, 10000, troop="CAVALRY"), U_(70, 10000), {}),
 ("F17 기병 1만 대 보병 1만, 숲", U_(70, 10000, troop="CAVALRY"), U_(70, 10000), dict(terrain="FOREST", frontage="NARROW")),
 ("F18 궁병 1만 대 보병 1만, 평지", U_(70, 10000, troop="ARCHER"), U_(70, 10000), {}),
 ("F19 기병 1만 대 궁병 1만, 평지", U_(70, 10000, troop="CAVALRY"), U_(70, 10000, troop="ARCHER"), {}),
 ("F20 수군 1만 대 보병 1만, 강변", U_(70, 10000, troop="NAVY"), U_(70, 10000), dict(terrain="RIVER", frontage="NORMAL")),
 ("F21 수군 1만 대 보병 1만, 평지", U_(70, 10000, troop="NAVY"), U_(70, 10000), {}),
 ("F22 구릉 높은 쪽 보병 1만 대 보병 1.2만", U_(70, 10000, high=True), U_(70, 12000), dict(terrain="HILL", frontage="NORMAL")),
]

if __name__ == "__main__":
    print("| 사례 | A 승 | B 승 | 무 | 평균 일수 | A 손실률 | B 손실률 | 패자 궤멸 |\n|---|---|---|---|---|---|---|---|")
    for name, a, b, kw in CASES:
        line(name, run(a, b, **kw))
