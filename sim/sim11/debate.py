# 11 문서 7장 설전 공식 검증 (05 8.5 대조표 그대로)
import random
from field import clamp

K_DEB, K_RATIO = 24.0, 2.0
TOPIC = 1.3; LISTEN_NEXT = 1.3; IDEAL = 1.25
CALM_K = 0.8; RAGE_AT = 30; RAGE_TURNS = 2; WIN_LINE = 30; TURNS = 6
START_CAP = 25
L, C, H, RB, LS = "LOGIC", "CAUSE", "HEART", "REBUT", "LISTEN"
TRI = {(L, C): 1.0, (C, H): 1.0, (H, L): 1.0, (L, L): .5, (C, C): .5, (H, H): .5}
COUNTER = {C: L, H: C, L: H}   # 상대가 x 를 내면 COUNTER[x] 가 이김

def start_bonus(fame_a, fame_b, away=False, aff_ba=0):
    f = clamp(10 * (fame_a - fame_b) / max(fame_a, fame_b, 1), -10, 10)
    return clamp(f - (10 if away else 0) + clamp(aff_ba / 10, -10, 10), -START_CAP, START_CAP)

def mult(me, op, me_prev, op_prev, turn):
    if me == LS: return 0.0
    if op == LS: return 0.5 if me in (L, C, H) else 0.0
    if me == RB:
        if op == RB: return 0.0
        return 1.5 if (turn > 1 and op == op_prev) else 0.0
    if op == RB:
        return 0.0 if (turn > 1 and me == me_prev) else 1.0
    return TRI.get((me, op), 0.0)

def power(u, mv): return u["wit"] if mv in (L, RB) else u["cha"] + (u.get("fame_add", 0) if mv == C else 0)
def resist(u, mv): return u["wit"] if mv in (L, RB, C) else u["cha"]

def pick(u, rng, rage, op_hist, topic):
    if rage: return rng.choice([C, H])
    st = u.get("style")
    if st == "smart" and len(op_hist) >= 2 and op_hist[-1] == op_hist[-2]: return RB
    if st == "stubborn" and op_hist is not None and u.get("_last") and rng.random() < 0.5: return u["_last"]
    w = {L: 3, C: 3, H: 3, RB: 1, LS: 1}
    if st == "smart" and op_hist:
        b = COUNTER.get(op_hist[-1]);
        if b: w[b] += 3
    if st == "careful" and not op_hist: w[LS] += 6
    if topic: w[topic] += 1
    ks = list(w); return rng.choices(ks, [w[k] for k in ks])[0]

def debate(a, b, rng, topic=None, start=0.0):
    st = start; calm = {"a": 100.0, "b": 100.0}; rage = {"a": 0, "b": 0}; raged = {"a": False, "b": False}
    hist = {"a": [], "b": []}; lis = {"a": False, "b": False}
    for turn in range(1, TURNS + 1):
        ma = pick(a, rng, rage["a"] > 0, hist["b"], topic); mb = pick(b, rng, rage["b"] > 0, hist["a"], topic)
        if turn == 1: ma = L if ma == RB else ma; mb = L if mb == RB else mb
        if rage["a"] and ma in (RB, LS): ma = C
        if rage["b"] and mb in (RB, LS): mb = C
        a["_last"], b["_last"] = ma, mb
        def push(side, u, o, me, op):
            prev_me = hist[side][-1] if hist[side] else None
            prev_op = hist["b" if side == "a" else "a"][-1] if hist["b" if side == "a" else "a"] else None
            m = mult(me, op, prev_me, prev_op, turn)
            if m == 0: return 0.0
            f = K_DEB * m * (power(u, me) / resist(o, me)) ** K_RATIO
            if topic and me == topic: f *= TOPIC
            if me == C and u.get("ideal") and u.get("ideal") == o.get("ideal"): f *= IDEAL
            if me == H: f *= 1 + o.get("aff_to_op", 0) / 200
            if lis[side]: f *= LISTEN_NEXT
            if rage[side] and me == L: f *= 0.5
            f *= u.get("atk", 1.0) / o.get("dfn", 1.0)
            return f * rng.uniform(0.85, 1.15)
        fa, fb = push("a", a, b, ma, mb), push("b", b, a, mb, ma)
        if mb == LS: fa *= 1.0  # 경청측이 절반만 받는 것은 mult 0.5 에 반영
        net = fa - fb; st += net
        loser = "b" if net > 0 else "a"
        calm[loser] -= abs(net) * CALM_K * (b if loser == "b" else a).get("calm_k", 1.0)
        for s in ("a", "b"): rage[s] = max(0, rage[s] - 1)
        for s, u in (("a", a), ("b", b)):
            if calm[s] < RAGE_AT and not raged[s]:
                raged[s] = True
                p = clamp(0.30 + 0.008 * (u.get("pride", 50) - 50) - 0.005 * (u.get("prudence", 50) - 50) - u.get("rage_res", 0), 0.05, 0.90)
                if rng.random() < p: rage[s] = RAGE_TURNS
        lis = {"a": ma == LS, "b": mb == LS}
        hist["a"].append(ma); hist["b"].append(mb)
        if st >= 100: return 2
        if st <= -100: return -2
    return 1 if st >= WIN_LINE else (-1 if st <= -WIN_LINE else 0)

def run(a, b, n=20000, seed=3, **kw):
    rng = random.Random(seed); c = {2: 0, 1: 0, 0: 0, -1: 0, -2: 0}
    for _ in range(n): c[debate(dict(a), dict(b), rng, **kw)] += 1
    return {k: v / n for k, v in c.items()}
