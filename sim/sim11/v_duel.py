import sys; sys.path.insert(0, ".")
from duel import *
Fx = lambda v, **kw: (lambda: Fighter(v, **kw))
print("| 무용 A 대 B | A 승 | B 승 | 무 | 쓰러짐 | 평균 합 |\n|---|---|---|---|---|---|")
for va, vb in [(70,70),(90,90),(75,70),(80,70),(90,80),(90,70),(90,60),(100,90),(100,80),(60,40),(95,85)]:
    r = run(Fx(va), Fx(vb)); print(f"| {va} 대 {vb} | {r['win']:.0%} | {r['lose']:.0%} | {r['draw']:.0%} | {r['ko']:.0%} | {r['rounds']:.1f} |")
print("\n| 조건 (A 대 B) | A 승 | B 승 | 무 |\n|---|---|---|---|")
for name, a, b in [
  ("80 천근력(duel.attack 중 ×1.10) 대 80", Fx(80, atk=1.10), Fx(80)),
  ("80 duel.attack 대(×1.20) 대 80", Fx(80, atk=1.20), Fx(80)),
  ("80 영보(duel.evade 중 ×1.10) 대 80", Fx(80, evade=1.10), Fx(80)),
  ("80 천양궁(first_strike 대) 대 80", Fx(80, first=True), Fx(80)),
  ("80 천근력 대 85", Fx(80, atk=1.10), Fx(85)),
  ("80 용맹형 대 80 신중형", Fx(80, style="brave"), Fx(80, style="careful")),
  ("80 읽기형(책략 90) 대 80 무작위", Fx(80, style="reader", wit=90), Fx(80)),
  ("75 읽기형(책략 90) 대 80 무작위", Fx(75, style="reader", wit=90), Fx(80)),
  ("80 + 무기 하(무용 +2 → 82, v1.1 1회 적용) 대 80", Fx(82), Fx(80)),
  ("80 + 무기 중(+4 → 84) 대 80", Fx(84), Fx(80)),
  ("80 + 무기 상(+6 → 86) 대 80", Fx(86), Fx(80)),
  ("80 + 무기 명품(+8 → 88) 대 80", Fx(88), Fx(80)),
  ("(비교) 무기 중을 두 번 넣었을 때: 무용 84 + 피해 ×(84/80)^1.5 별도", Fx(84, atk=(84/80)**1.5), Fx(80)),
  ("80 경상(체력 ×0.9, 무용 −5) 대 80", lambda: (lambda f: (setattr(f, 'hp', f.hp0 * 0.9), setattr(f, 'hp0', f.hp0 * 0.9), f)[2])(Fighter(75)), Fx(80)),
  ("80 신청자(기세 +10) 대 80", Fx(80, mom=10), Fx(80)),
]:
    r = run(a, b); print(f"| {name} | {r['win']:.0%} | {r['lose']:.0%} | {r['draw']:.0%} |")
print("\n| 병사 무리 (훈련·병력) | 가상 무용 | 무용 60 장수 승 | 무용 80 장수 승 | 무용 95 장수 승 |\n|---|---|---|---|---|")
for trn, tr in [(40, 1000), (60, 5000), (80, 10000), (90, 30000)]:
    mv = round(mob_valor(trn, tr)); row = []
    for v in (60, 80, 95):
        r = run(Fx(v), Fx(mv), n=8000); row.append(f"{r['win']:.0%}")
    print(f"| 훈련 {trn}·{tr}명 | {mv} | " + " | ".join(row) + " |")
import math
print("\n보조 계산: estimate_duel 지수 (결판 비율 = 1 / (1 + (B/A)^k))\n| 무용 A 대 B | 결판 중 A 비율 | k | 무승부 |\n|---|---|---|---|")
for va, vb in [(75,70),(80,70),(90,80),(90,70),(90,60),(100,90),(100,80),(60,40)]:
    r = run(Fx(va), Fx(vb), n=8000); dec = r['win'] / (r['win'] + r['lose'])
    print(f"| {va} 대 {vb} | {dec:.3f} | {math.log(dec / (1 - dec)) / math.log(va / vb):.2f} | {r['draw']:.3f} |")
