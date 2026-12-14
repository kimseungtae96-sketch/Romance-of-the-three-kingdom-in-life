# 11 문서 8장 설전 검증 (05 8.5 대조표 그대로)
import random, sys

K_DEB = float(sys.argv[1]) if len(sys.argv) > 1 else 24
K_RATIO = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0
TOPIC = 1.3
LISTEN_NEXT = 1.3
CALM_K = 0.8
RAGE_AT = 30
WIN_LINE = 30
L, C, H, RB, LS = "LOGIC", "CAUSE", "HEART", "REBUT", "LISTEN"
TRI = {(L, C): 1.0, (C, H): 1.0, (H, L): 1.0, (L, L): .5, (C, C): .5, (H, H): .5}

def base_mult(me, op, op_prev, turn):
    if op == LS:  # 상대 경청: 상대가 절반만 받음
        return 0.5 if me in (L, C, H) else 0.0
    if me == LS: return 0.0
    if me == RB:
        if op == RB: return 0.0
        return 1.5 if (turn > 1 and op == op_prev) else 0.0
    if op == RB:
        # 상대 반박 성립(내가 반복) 이면 0, 아니면 1.0
        return None  # 호출부에서 처리
    return TRI.get((me, op), 0.0)

def stat(u, mv, side):
    if mv in (L, RB): return u["wit"]
    return u["cha"] + (u.get("fame_bonus", 0) if mv == C else 0)

def resist(u, mv):
    if mv in (L, RB, C): return u["wit"]
    return u["cha"]

def pick(u, rng, rage, prev_op, topic):
    if rage:
        return rng.choice([C, H])
    if u.get("style") == "smart" and prev_op and prev_op[-1:] == prev_op[-2:-1] and len(prev_op) >= 2:
        return RB
    w = {L: 3, C: 3, H: 3, RB: 1, LS: 1}
    if u.get("style") == "smart":
        # 상대가 지난 턴에 낸 수를 이기는 수 비율 증가
        if prev_op:
            beat = {L: H, C: L, H: C}.get(prev_op[-1])
            if beat: w[beat] += 3
    if topic: w[topic] += 1
    ks = list(w); return rng.choices(ks, [w[k] for k in ks])[0]

def debate(a, b, rng, topic=None, start=0):
    st = start; ca = cb = 100.0
    ra = rb = 0; pa = pb = None; ha = []; hb = []
    lis_a = lis_b = False
    for turn in range(1, 7):
        ma = pick(a, rng, ra > 0, hb, topic); mb = pick(b, rng, rb > 0, ha, topic)
        if turn == 1 and ma == RB: ma = L
        if turn == 1 and mb == RB: mb = L
        def push(me, op, my_prev, op_prev, u, o, lis, rage):
            m = base_mult(me, op, op_prev, turn)
            if m is None:
                m = 0.0 if (turn > 1 and me == my_prev) else TRI_PLAIN(me)
            if m == 0: return 0.0
            f = K_DEB * m * (stat(u, me, 0) / resist(o, me)) ** K_RATIO
            if topic and me == topic: f *= TOPIC
            if lis: f *= LISTEN_NEXT
            if rage and me == L: f *= 0.5
            return f * rng.uniform(0.85, 1.15)
        fa = push(ma, mb, pa, pb, a, b, lis_a, ra > 0)
        fb = push(mb, ma, pb, pa, b, a, lis_b, rb > 0)
        st += fa - fb
        if fa - fb > 0: cb -= (fa - fb) * CALM_K
        elif fb - fa > 0: ca -= (fb - fa) * CALM_K
        ra = max(0, ra - 1); rb = max(0, rb - 1)
        for side in ("a", "b"):
            u = a if side == "a" else b
            calm = ca if side == "a" else cb
            if calm < RAGE_AT and not u.get("raged"):
                p = 0.30 + (u.get("pride", 50) - 50) * 0.008 - (u.get("prudence", 50) - 50) * 0.005
                u["raged"] = True
                if rng.random() < max(0.05, min(0.9, p)):
                    if side == "a": ra = 2
                    else: rb = 2
        lis_a, lis_b = ma == LS, mb == LS
        pa, pb = ma, mb; ha.append(ma); hb.append(mb)
        if st >= 100: return 2
        if st <= -100: return -2
    return 1 if st >= WIN_LINE else (-1 if st <= -WIN_LINE else 0)

def TRI_PLAIN(me):
    return 1.0 if me in (L, C, H) else 0.0

def run(a, b, n=20000, topic=None, seed=3):
    rng = random.Random(seed); c = {2: 0, 1: 0, 0: 0, -1: 0, -2: 0}
    for _ in range(n):
        c[debate(dict(a), dict(b), rng, topic)] += 1
    return {k: v / n for k, v in c.items()}

if __name__ == "__main__":
    print(f"K_DEB={K_DEB} K_RATIO={K_RATIO}")
    cases = [
        ("책략70·인망70 vs 같음", dict(wit=70, cha=70), dict(wit=70, cha=70)),
        ("책략90·인망60 vs 책략60·인망60", dict(wit=90, cha=60), dict(wit=60, cha=60)),
        ("책략80·인망70 vs 책략70·인망70", dict(wit=80, cha=70), dict(wit=70, cha=70)),
        ("책략60·인망90 vs 책략60·인망60", dict(wit=60, cha=90), dict(wit=60, cha=60)),
        ("책략95·인망50 vs 책략50·인망95", dict(wit=95, cha=50), dict(wit=50, cha=95)),
        ("책략90 영리형 vs 책략90 보통", dict(wit=90, cha=70, style="smart"), dict(wit=90, cha=70)),
        ("책략70 vs 70, 상대 자존 90", dict(wit=70, cha=70), dict(wit=70, cha=70, pride=90, prudence=20)),
    ]
    for name, a, b in cases:
        r = run(a, b)
        print(f"{name:34s} 완승 {r[2]:5.1%} 우세 {r[1]:5.1%} 무 {r[0]:5.1%} 우세패 {r[-1]:5.1%} 완패 {r[-2]:5.1%}")
    r = run(dict(wit=70, cha=70), dict(wit=70, cha=70), topic=H)
    print(f"{'같은 능력, 화제=감화(양쪽 공개)':34s} 완승 {r[2]:5.1%} 우세 {r[1]:5.1%} 무 {r[0]:5.1%}")
