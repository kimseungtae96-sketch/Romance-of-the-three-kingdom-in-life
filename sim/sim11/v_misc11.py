# 11 v1.1 손 계산 표 생성 (검문·체류·탐문·산적·시야·FieldScheme·병합판·장병 위무)
import sys; sys.path.insert(0, ".")
from misc11 import *
import duel as D

P = print
P("## 검문 발각 (03 4.8)\n\n| 장면 | 발각 확률 | 체류 5일 누적 | 체류 30일 누적 |\n|---|---|---|---|")
rows = [
 ("G1 무명 장수(명성 50·책략 60), 적 도시(수비 책략 70), 아는 사람 0, 보통 모드", dict(node="CITY", fame=50, known=0, def_wit=70, my_wit=60)),
 ("G2 G1 + 잠행", dict(node="CITY", fame=50, known=0, def_wit=70, my_wit=60, stealth=True)),
 ("G3 G2 + 미복행(move.stealth 중 −0.10)", dict(node="CITY", fame=50, known=0, def_wit=70, my_wit=60, stealth=True, hook_stealth=0.10)),
 ("G4 명장(명성 700·책략 80), 적 관문(수비 책략 60), 아는 사람 2, 잠행", dict(node="GATE", fame=700, known=2, def_wit=60, my_wit=80, stealth=True)),
 ("G5 G4 + 미복행 + 뇌물 150금 수락(저항 0.10)", dict(node="GATE", fame=700, known=2, def_wit=60, my_wit=80, stealth=True, hook_stealth=0.10, bribe=150)),
 ("G6 G4 + 뇌물 150금, 청렴한 수비 지휘관이 거절", dict(node="GATE", fame=700, known=2, def_wit=60, my_wit=80, stealth=True, bribe=150, bribe_refused=True)),
 ("G7 수배자(명성 300·책략 60), 적 도시(수비 70·방첩 2), 아는 사람 1, 잠행", dict(node="CITY", fame=300, known=1, def_wit=70, my_wit=60, stealth=True, wanted=True, ci=2)),
 ("G8 무명 장수, 적 마을, 보통 모드", dict(node="VILLAGE", fame=50, known=0, def_wit=50, my_wit=60)),
]
for n, kw in rows:
    p = p_gate(**kw); P(f"| {n} | {p:.0%} | {p_stay_cum(p,5):.0%} | {p_stay_cum(p,30):.0%} |")
P("\n뇌물 효과 (수락, 저항 0.10): " + ", ".join(f"{a}금 −{SCH_W_BRIBE*math.log(1+a/SCH_BRIBE_REF)*0.9:.2f}" for a in (20, 50, 150, 500)))
P("\n## 탐문 (03 5.7, 한 번 = MV_SEARCH_DAYS 3일)\n\n| 장면 | 한 번 성공 | 3번 안에 | 기대 일수 |\n|---|---|---|---|")
for n, kw in [
 ("S1 이름난 은자(명성 400·은둔 1년), 마을. 탐문자 인망 70·책략 60·명성 200, 대상 지정", dict(node="VILLAGE", cha=70, wit=60, fame_s=200, fame_t=400, hidden_days=360)),
 ("S2 숨은 인재(명성 30·은둔 3년), 도시. 탐문자 인망 60·책략 60·명성 100", dict(node="CITY", cha=60, wit=60, fame_s=100, fame_t=30, hidden_days=1080)),
 ("S3 S2 와 같은 대상, 마을", dict(node="VILLAGE", cha=60, wit=60, fame_s=100, fame_t=30, hidden_days=1080)),
 ("S4 S1, 대상 지정 없이 (그 노드의 숨은 인물 아무나)", dict(node="VILLAGE", cha=70, wit=60, fame_s=200, fame_t=400, hidden_days=360, targeted=False)),
 ("S5 명망가 탐문자(인망 90·명성 600)가 S2 대상을 도시에서", dict(node="CITY", cha=90, wit=70, fame_s=600, fame_t=30, hidden_days=1080)),
]:
    p = p_search(**kw); P(f"| {n} | {p:.0%} | {1-(1-p)**3:.0%} | {3/p:.0f}일 |")
P("\n## 산적 싸움 (03 5.6 E09 → 05 6.5)\n\n| 산적 규모 | 인원·훈련 | 가상 무용 | 무용 30 | 무용 50 | 무용 70 | 무용 90 | 무용 50 + 수행원 5 |\n|---|---|---|---|---|---|---|---|")
for g, (tr, trn) in BANDIT_GRADE.items():
    mv = round(mob_valor(trn, tr)); row = []
    for v in (30, 50, 70, 90, 50 + solo_valor_bonus(escort=5)):
        r = D.run(lambda v=v: D.Fighter(v), lambda mv=mv: D.Fighter(mv), n=6000); row.append(f"{r['win']:.0%}")
    P(f"| {g} | {tr}명·{trn} | {mv} | " + " | ".join(row) + " |")
P("\n노출 배율 exposure: 혼자 1.00, 잠행 0.60, 3인 동행 0.63, 수행원 5명 0.57, 금 300 이상 소지 1.50, 잠행+수행원 5 = %.2f" % exposure(stealth=True, escort=5))
P("\n먼저 발견 확률(책략 60): 보통 %.0f%%, 잠행 %.0f%%, 응시안(중 ×1.25) %.0f%%" % (100*p_first_sight(60), 100*p_first_sight(60, True), 100*p_first_sight(60, sight_mul=1.25)))
P("\n## sight.range — 평지에서 마주 오는 보병 1만 두 부대(서로 60리/일로 접근)의 먼저 발견 확률\n\n| 훅 | 배율 | 발견 거리 | 상대보다 먼저 볼 확률 | 개인(혼자) 대 부대 1만, 개인이 먼저 볼 확률 |\n|---|---|---|---|---|")
base = 30 * 1.2 * (10000 / 5000) ** 0.3
per_unit = 15 * 1.2 * (10000 / 5000) ** 0.3; unit_sees_person = 30 * 1.2 * 0.5
for nm, m in [("없음", 1.0), ("소", 1.10), ("중", 1.25), ("대", 1.50), ("(비교) 정찰·경계 행군 MV_SCOUT_SIGHT_MULT", 2.0)]:
    P(f"| {nm} | ×{m:.2f} | {base*m:.0f}리 | {max(0,(base*m-base)/60):.0%} | {max(0,(per_unit*m-unit_sees_person)/90):.0%} |")
P("\n## FieldScheme 성공 확률 (04 v0.2.1 7.2.1 식, 11 v1.1 값)\n\n| 장면 | 성공 |\n|---|---|")
for n, k, a, d, ctx, fc, ha, hd in [
 ("화공, 책략 80 대 70, 숲, 가을", "FIRE", 80, 70, "FIELD", dict(terrain="FOREST", season="AUTUMN"), 0, 0),
 ("화공, 책략 70 대 70, 평지, 여름", "FIRE", 70, 70, "FIELD", dict(terrain="PLAIN", season="SUMMER"), 0, 0),
 ("화공, 책략 70 대 70, 평지, 봄, 상대 공성 부대", "FIRE", 70, 70, "FIELD", dict(terrain="PLAIN", season="SPRING", target_is_siege_unit=True), 0, 0),
 ("교란, 책략 80 대 70, 상대 훈련 80", "DISRUPT", 80, 70, "FIELD", dict(target_training=80), 0, 0),
 ("거짓 퇴각, 책략 80 대 70, 내 훈련 70", "FEINT_RETREAT", 80, 70, "FIELD", dict(own_training=70), 0, 0),
 ("고무, 인망 80, 현재 사기 30", "RALLY", 80, 0, "FIELD", dict(current_morale=30), 0, 0),
 ("고무, 인망 60, 현재 사기 15", "RALLY", 60, 0, "FIELD", dict(current_morale=15), 0, 0),
 ("수공(야전), 책략 85 대 60, 강변, 여름", "FLOOD", 85, 60, "FIELD", dict(season="SUMMER"), 0, 0),
 ("수공(야전), 책략 70 대 70, 강변, 겨울", "FLOOD", 70, 70, "FIELD", dict(season="WINTER"), 0, 0),
 ("수공(야전), 책략 70 대 70, 겨울 + 08 계기", "FLOOD", 70, 70, "FIELD", dict(season="WINTER", event_boost=True), 0, 0),
 ("역공 계략(화공), 수비 책략 70 대 공격 총대장 70, 등성루 있음, 가을", "FIRE", 70, 70, "SIEGE_DEF", dict(season="AUTUMN", engines=["CATAPULT", "TOWER"]), 0, 0),
 ("매복 미발각, 매복 책략 80 대 접근 60, 5천, 3일째, 정찰 없음", "AMBUSH", 80, 60, "FIELD", dict(ambush_troops=5000, ambush_days=3), 0, 0),
 ("매복 미발각, 같은 매복, 접근측 책략 90 + 복병안 중 + 정찰", "AMBUSH", 80, 90, "FIELD", dict(ambush_troops=5000, ambush_days=3, approach_scouted=True), 0, 0.10),
 ("매복 미발각, 책략 80 대 60, 접근측이 미끼 정보(LURE)를 믿음", "AMBUSH", 80, 60, "FIELD", dict(ambush_troops=5000, ambush_days=3, lure_known=True), 0, 0),
 ("매복 미발각, 책략 80 대 60, 12일째 (오래 숨음)", "AMBUSH", 80, 60, "FIELD", dict(ambush_troops=5000, ambush_days=12), 0, 0),
]:
    P(f"| {n} | {p_scheme(k, a, d, ctx, fc, ha, hd):.0%} |")
P("\n## 병합판 가산 (04 6.9, 02 R12) — 다른 항이 같을 때 수락 쪽 효용 차와 수락 확률 변화 (τ 0.25 / 0.125)\n\n| 장면 | 병합 3항 합 | 수락 확률 (τ 0.25) | 수락 확률 (τ 0.125, 신중) |\n|---|---|---|---|")
for n, kw in [
 ("A 군주 사망 직후 어린 후계(야망 30·자존 40), 도독 자리(VICEROY)·등급 보장 4 (기대 4)", dict(expect_rank=4, offered_rank=4, post="VICEROY", succ=True, ambition=30, pride=40)),
 ("B 야심 큰 종속 군주(야망 85·자존 80), 태수 자리(GOVERNOR)·등급 3 (기대 4)", dict(expect_rank=4, offered_rank=3, post="GOVERNOR", succ=False, ambition=85, pride=80)),
 ("C 보통 군주(야망 55·자존 55), 등급만(RANK_ONLY)·등급 3 (기대 4)", dict(expect_rank=4, offered_rank=3, post="RANK_ONLY", succ=False, ambition=55, pride=55)),
 ("D C 와 같은 군주, 도독 자리·등급 4", dict(expect_rank=4, offered_rank=4, post="VICEROY", succ=False, ambition=55, pride=55)),
]:
    u = annex_terms(**kw); P(f"| {n} | {u:+.2f} | {p_choose(u, 0.25):.0%} | {p_choose(u, 0.125):.0%} |")
P("\n(다른 항 합이 0 — 수락·거절이 반반인 상태 — 에서 병합 3항만 더했을 때. 실제 수락은 전력비·우호도 등 04 6.5 항이 함께 정한다)")
P("\n## 장병 위무(CHEER) — battle.morale 을 작업 배율로 환산 (1 + 0.05 × hook_add)\n\n| 특기 | 전장 (하루) | CHEER 작업 배율 | 3일 작업 사기 증가 (능력 0.7, 포화 전) |\n|---|---|---|---|")
for nm, a in [("없음", 0), ("소", 1), ("중", 2), ("대", 4)]:
    P(f"| {nm} | +{a}/일 | ×{1+0.05*a:.2f} | {2*0.7*3*(1+0.05*a):.1f} |")
