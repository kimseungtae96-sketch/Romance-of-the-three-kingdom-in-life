# 11 문서 4장 야전 공식 검증 시뮬레이션 (1:1 부대, 하루 단위)
import math, random, sys

R_BASE = 0.04
K_STAT = 0.010
ADV = {1: 1.4, 0: 1.0, -1: 0.7}
TACS = ["ASSAULT", "CHARGE", "HOLD", "VOLLEY", "FLANK"]
# 행 = 나, 열 = 상대 : +1 유리, 0 대등, -1 불리 (05 4.4)
M = {
 "ASSAULT": {"ASSAULT":0,"CHARGE":-1,"HOLD":-1,"VOLLEY":1,"FLANK":1},
 "CHARGE":  {"ASSAULT":1,"CHARGE":0,"HOLD":-1,"VOLLEY":1,"FLANK":-1},
 "HOLD":    {"ASSAULT":1,"CHARGE":1,"HOLD":0,"VOLLEY":-1,"FLANK":-1},
 "VOLLEY":  {"ASSAULT":-1,"CHARGE":-1,"HOLD":1,"VOLLEY":0,"FLANK":1},
 "FLANK":   {"ASSAULT":-1,"CHARGE":1,"HOLD":1,"VOLLEY":-1,"FLANK":0},
}
GIVE = {"ASSAULT":1.0,"CHARGE":1.3,"HOLD":0.7,"VOLLEY":0.9,"FLANK":0.9}
TAKE = {"ASSAULT":1.0,"CHARGE":1.2,"HOLD":0.75,"VOLLEY":1.0,"FLANK":1.0}
READ_K = 0.010
READ_CAP = 0.40
def pick(u, rng):
    if u.w: return rng.choices(u.tacs, weights=u.w)[0]
    return rng.choice(u.tacs)
APT = [0.8, 1.0, 1.08, 1.15, 1.22]

class U:
    def __init__(s, cmd, troops, valor=70, cha=60, morale=70, training=60, apt=1, wit=60, frontage=10**9):
        s.cmd=cmd; s.troops=troops; s.valor=valor; s.cha=cha; s.morale=morale
        s.training=training; s.apt=apt; s.wit=wit; s.front=frontage
        s.tacs=list(TACS); s.w=None; s.hold_terrain=1.0; s.ent=0; s.conf=0; s.flank=False; s.lost=0; s.start=troops

def dmg(a, b, ta, tb, rng):
    front = min(a.troops, a.front)
    m = ADV[M[ta][tb]]
    g = GIVE[ta]
    if ta == "CHARGE":
        g *= 1 + 0.004 * (a.valor - 60)
    t = TAKE[tb]
    if tb == "HOLD":
        t *= 1 - 0.05 * min(b.ent, 3)
    if tb == "VOLLEY" and ta in ("VOLLEY", "HOLD"):
        t *= 0.6
    if b.flank: t *= 1.25
    if tb == 'HOLD': t *= b.hold_terrain
    stat = math.exp(K_STAT * max(-60, min(60, a.cmd - b.cmd)))
    trn = (0.8 + 0.004 * a.training) * (1.1 - 0.002 * b.training)
    mor = 0.6 + 0.004 * a.morale
    if b.morale < 40: t *= 1.15
    if a.conf: g *= 0.8
    if b.conf: t *= 1.2
    return front * R_BASE * stat * m * g * t * trn * mor * APT[a.apt] * rng.uniform(0.9, 1.1)

def choose(u, other, rng, policy, last_other):
    if policy == "random":
        return rng.choice(TACS)
    if policy == "reader":  # 책략 차로 상대 후보 2개를 봄
        p = max(0, min(0.6, (u.wit - other.wit) * 0.02))
        return None, p
    return rng.choice(TACS)

def fight(A, B, rng, pa="random", pb="random", maxday=60):
    for day in range(1, maxday + 1):
        ta = "HOLD" if A.conf else pick(A, rng)
        tb = "HOLD" if B.conf else pick(B, rng)
        # 읽기: 책략 우위 쪽이 확률로 상대 후보 2개(진짜 포함)를 보고 둘 다에 지지 않는 수를 고름
        for (me, other, side) in ((A, B, 0), (B, A, 1)):
            if me.conf: continue
            p = max(0.0, min(READ_CAP, (me.wit - other.wit) * READ_K))
            if p > 0 and rng.random() < p:
                real = tb if side == 0 else ta
                fake = rng.choice([t for t in (other.tacs) if t != real] or [real])
                best = max(rng.sample(me.tacs, len(me.tacs)), key=lambda t: (M[t][real] + M[t][fake], min(M[t][real], M[t][fake])))
                if side == 0: ta = best
                else: tb = best
        dA = dmg(A, B, ta, tb, rng)   # A가 B에게
        dB = dmg(B, A, tb, ta, rng)
        # 돌격 혼란
        for (atk, df, t_atk, t_df) in ((A, B, ta, tb), (B, A, tb, ta)):
            if t_atk == "CHARGE" and M[t_atk][t_df] >= 0 and not df.conf:
                p = 0.25 - (df.cmd - 50) * 0.005 - (df.training - 50) * 0.003
                if rng.random() < max(0.05, min(0.9, p)): df.conf = 2
        sA, sB = A.troops, B.troops
        B.troops = max(0, B.troops - dB*0 - dA); A.troops = max(0, A.troops - dB)
        B.lost += dA; A.lost += dB
        for (me, other, t_me, t_o, recv, gave, s_me, s_o) in ((A, B, ta, tb, dB, dA, sA, sB), (B, A, tb, ta, dA, dB, sB, sA)):
            dm = 3 * M[t_me][t_o]
            neg = 200 * recv / max(1, s_me) + 1
            if me.troops > me.front: neg *= 0.8
            dm += -neg + 80 * gave / max(1, s_o) + (me.cha - 50) / 25
            me.morale = max(0, min(100, me.morale + dm))
        for (me, t_me, t_o) in ((A, ta, tb), (B, tb, ta)):
            me.ent = me.ent + 1 if t_me == "HOLD" else 0
        A.flank = (tb == "FLANK" and M["FLANK"][ta] > 0)
        B.flank = (ta == "FLANK" and M["FLANK"][tb] > 0)
        for me in (A, B):
            if me.conf: me.conf -= 1
        ra, rb = A.morale < 20 or A.troops <= 0, B.morale < 20 or B.troops <= 0
        if ra or rb:
            if ra and rb: return 0, day
            return (1 if rb else -1), day
    return 0, maxday

def run(name, mkA, mkB, n=4000, seed=1):
    rng = random.Random(seed)
    w = l = d = 0; days = 0; lossA = lossB = 0
    for i in range(n):
        A, B = mkA(), mkB()
        r, dd = fight(A, B, rng)
        if r > 0: w += 1
        elif r < 0: l += 1
        else: d += 1
        days += dd; lossA += A.lost / A.start; lossB += B.lost / B.start
    print(f"{name:38s} A승 {w/n:5.1%} B승 {l/n:5.1%} 무 {d/n:5.1%} | 평균 {days/n:4.1f}일 | 손실률 A {lossA/n:5.1%} B {lossB/n:5.1%}")

if __name__ == "__main__":
    run("S1 지휘90 vs 60, 1만:1만 평지", lambda: U(90, 10000), lambda: U(60, 10000))
    run("S2 지휘70 vs 70, 1만:1만", lambda: U(70, 10000), lambda: U(70, 10000))
    run("S3 지휘80 vs 70, 1만:1만", lambda: U(80, 10000), lambda: U(70, 10000))
    run("S4 지휘70 1만 vs 70 2만 평지", lambda: U(70, 10000), lambda: U(70, 20000))
    run("S5 지휘70 3천 vs 70 2만 잔도(2500)", lambda: U(70, 3000, frontage=2500), lambda: U(70, 20000, frontage=2500))
    run("S6 지휘70 5천 vs 70 2만 좁음(6000)", lambda: U(70, 5000, frontage=6000), lambda: U(70, 20000, frontage=6000))
    run("S7 지휘90 1만 vs 60 1.5만", lambda: U(90, 10000), lambda: U(60, 15000))
    run("S8 지휘60·책략90 vs 지휘80·책략50", lambda: U(60, 10000, wit=90), lambda: U(80, 10000, wit=50))
    run("S9 지휘90 vs 60, 적성 달인 vs 미숙", lambda: U(90, 10000, apt=4), lambda: U(60, 10000, apt=0))
    run("S10 훈련90·사기90 vs 훈련30·사기50", lambda: U(70, 10000, training=90, morale=90), lambda: U(70, 10000, training=30, morale=50))

def mk(cmd, troops, tacs=None, w=None, hold_terrain=1.0, **kw):
    def f():
        u = U(cmd, troops, **kw)
        if tacs: u.tacs = tacs
        u.w = w; u.hold_terrain = hold_terrain
        return u
    return f

def extra():
    P = ["ASSAULT", "HOLD"]
    run("S5b 잔도 보병 3천(견수70%) vs 보병 2만", mk(70, 3000, P, [3, 7], 0.85, frontage=2500), mk(70, 20000, P, frontage=2500))
    PV = ["ASSAULT", "HOLD", "VOLLEY"]
    run("S5c 잔도 보병 3천(견수70%) vs 궁병 2만", mk(70, 3000, P, [3, 7], 0.85, frontage=2500), mk(70, 20000, PV, frontage=2500))
    run("S8b 지휘60·책략90 vs 지휘80·책략50 (읽기 수정)", mk(60, 10000, wit=90), mk(80, 10000, wit=50))
    run("S8c 지휘70·책략80 vs 지휘70·책략60", mk(70, 10000, wit=80), mk(70, 10000, wit=60))
