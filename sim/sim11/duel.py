# 11 문서 6장 일기토 공식 검증 (05 7.5 대조표 그대로)
import random
from field import clamp

K_DUEL, K_RATIO, K_EXPOSED = 16.0, 1.5, 1.5
MOM_DIV = 250          # 기세 보정 = 1 + 기세 / 250
FIRST_MOM = 10          # 선제(duel.first_strike) 시작 기세
DECISION = 0.15        # 판정승: 체력 비율 차
SURRENDER_HP = 0.20    # 항복 판단 시작 체력 비율
RESCUE_HP = 0.25
P, G, F_, R, FIN, W = "POWER", "GUARD", "FEINT", "ROAR", "FINISHER", "WITHDRAW"
# (내가 주는 배율, 내 기세 변화, 무방비 여부) — 기세 None = 0으로 초기화
T = {
 P:   {P: (0.6, 0), G: (0, -20), F_: (1.2, 20), R: (1.2, 20, 1), FIN: (0, -10)},
 G:   {P: (0.8, 20), G: (0, 0), F_: (0, -20), R: (0, 0), FIN: (0, 0)},
 F_:  {P: (0, -10), G: (1.0, 20), F_: (0, 0), R: (1.0, 20, 1), FIN: (0, -10)},
 R:   {P: (0, 40), G: (0, 40), F_: (0, 40), R: (0, 40), FIN: (0, 40)},
 FIN: {P: (2.0, None), G: (1.0, None), F_: (2.0, None), R: (2.0, None, 1), FIN: (1.0, None)},
}
COUNTER = {P: G, G: F_, F_: P}  # 상대가 x 를 내면 COUNTER[x] 가 이김: 강공←막기, 막기←허초, 허초←강공

def hp0(v, con=50, health=100, injury=None):
    h = (70 + 0.3 * v + 0.1 * (con - 50)) * (0.6 + 0.4 * health / 100)
    return h * (0.9 if injury == "LIGHT" else 1.0)

class Fighter:
    def __init__(s, valor, style="rand", wit=60, con=50, health=100, atk=1.0, evade=1.0, first=False, mom=0):
        s.v = valor; s.style = style; s.wit = wit; s.atk = atk; s.evade = evade; s.first = first
        s.hp = s.hp0 = hp0(valor, con, health); s.mom = mom + (FIRST_MOM if first else 0); s.hist = []

def pick(me, op, rng, op_move_seen=None):
    if op_move_seen is not None:
        return COUNTER.get(op_move_seen, P) if op_move_seen != R else P
    if me.mom >= 100:
        if me.style == "brave" or op.hist[-3:].count(G) < 2: return FIN
    if me.style == "reader" and len(op.hist) >= 2:
        # 책략 높음: 지난 3합 최빈 수를 이기는 수를 확률 (책략-40)/100 로
        last = [m for m in op.hist[-3:] if m in COUNTER]
        if last and rng.random() < clamp((me.wit - 40) / 100, 0, 0.6):
            mf = max(set(last), key=last.count); return COUNTER[mf]
    w = {"rand": [1, 1, 1, 1], "brave": [4, 2, 2, 2], "careful": [2, 4, 2, 1], "reader": [1, 1, 1, 1]}[me.style]
    return rng.choices([P, G, F_, R], w)[0]

def duel(a, b, rng, rounds=10):
    for rnd in range(1, rounds + 1):
        mb = pick(b, a, rng); ma = pick(a, b, rng)
        if rnd == 1 and a.first and not b.first: ma = pick(a, b, rng, mb)
        if rnd == 1 and b.first and not a.first: mb = pick(b, a, rng, ma)
        ea, eb = T[ma][mb], T[mb][ma]
        def dmg(e, me, op):
            if e[0] == 0: return 0.0
            mom = 1 + me.mom / MOM_DIV if e[1] is not None else 1.0
            exp = K_EXPOSED if len(e) > 2 else 1.0
            return K_DUEL * e[0] * (me.v / op.v) ** K_RATIO * mom * me.atk / op.evade * exp * rng.uniform(0.85, 1.15)
        da, db = dmg(ea, a, b), dmg(eb, b, a)
        b.hp -= da; a.hp -= db
        a.mom = 0 if ea[1] is None else clamp(a.mom + ea[1], 0, 100)
        b.mom = 0 if eb[1] is None else clamp(b.mom + eb[1], 0, 100)
        a.hist.append(ma); b.hist.append(mb)
        if a.hp <= 0 or b.hp <= 0:
            if a.hp <= 0 and b.hp <= 0: return 0, "KO2", rnd
            return (1 if b.hp <= 0 else -1), "KO", rnd
    d = a.hp / a.hp0 - b.hp / b.hp0
    if d >= DECISION: return 1, "DEC", rounds
    if d <= -DECISION: return -1, "DEC", rounds
    return 0, "DRAW", rounds

def run(mka, mkb, n=20000, seed=7):
    rng = random.Random(seed); w = l = ko = 0; rr = 0
    for _ in range(n):
        r, k, rd = duel(mka(), mkb(), rng); w += r > 0; l += r < 0; ko += k.startswith("KO"); rr += rd
    return dict(win=w / n, lose=l / n, draw=1 - (w + l) / n, ko=ko / n, rounds=rr / n)

def p_withdraw(v_me, v_op, hp_ratio, horse=0.0, evade_tier=0.0):
    return clamp(0.40 + 0.015 * (v_me - v_op) + horse + evade_tier - 0.3 * (1 - hp_ratio), 0.05, 0.95)

def mob_valor(training, troops):
    import math
    return clamp(25 + 0.3 * training + 8 * math.log10(max(100, troops) / 100), 20, 80)
