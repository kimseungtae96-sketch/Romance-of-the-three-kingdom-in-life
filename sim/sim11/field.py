# 11 문서 3장 야전 공식 — 문서 의사 코드와 1:1 대응하는 검증용 구현 (v1.1: 05 v0.2 퇴각 순서 반영)
import math, random

def clamp(x, lo, hi): return max(lo, min(hi, x))

# ---- 상수 (11 문서 3장 표) ----
R0 = 0.035           # 기본 일일 피해율 (전열 병력 대비)
K_CMD = 0.009        # 지휘 차 계수
CMD_CAP = 60
ADV = {1: 1.45, 0: 1.00, -1: 0.70}
GIVE = {"ASSAULT": 1.0, "CHARGE": 1.3, "HOLD": 0.7, "VOLLEY": 0.9, "FLANK": 0.9, "STRATAGEM": 0.0, "RETREAT": 0.3}
TAKE = {"ASSAULT": 1.0, "CHARGE": 1.2, "HOLD": 0.75, "VOLLEY": 1.0, "FLANK": 1.0, "STRATAGEM": 0.75, "RETREAT": 1.0}
AS_MATRIX = {"STRATAGEM": "HOLD", "RETREAT": "FLANK"}
M = {
 "ASSAULT": {"ASSAULT": 0, "CHARGE": -1, "HOLD": -1, "VOLLEY": 1, "FLANK": 1},
 "CHARGE":  {"ASSAULT": 1, "CHARGE": 0, "HOLD": -1, "VOLLEY": 1, "FLANK": -1},
 "HOLD":    {"ASSAULT": 1, "CHARGE": 1, "HOLD": 0, "VOLLEY": -1, "FLANK": -1},
 "VOLLEY":  {"ASSAULT": -1, "CHARGE": -1, "HOLD": 1, "VOLLEY": 0, "FLANK": 1},
 "FLANK":   {"ASSAULT": -1, "CHARGE": 1, "HOLD": 1, "VOLLEY": -1, "FLANK": 0},
}
ENTRENCH_PER_DAY, ENTRENCH_MAX = 0.05, 3
VOLLEY_SAFE = 0.6     # 사격측이 사격·견수 상대에게 받는 피해 배율
FLANK_NEXT = 1.25     # 측면 보정 (다음 날 받는 피해)
ARROW = {2: 1.20, 1: 1.10, 0: 1.00, -1: 0.90, -2: 0.80}
# 진형: 공격, 방어, 사격, 기동, 계략저항 (화살표 단계)
FORM = {"MARCH": (-2, -2, -1, 1, -1), "LINE": (0, 0, 2, -1, 0), "WEDGE": (2, -1, -1, 0, 0),
        "RING": (-1, 2, 0, -2, 1), "SKIRMISH": (-1, 0, 1, 2, 2)}
APT = [0.80, 1.00, 1.08, 1.15, 1.22]
TER = {
 "INFANTRY": dict(PLAIN=1.0, HILL=1.0, MOUNTAIN=1.0, FOREST=1.0, MARSH=0.9, RIVER=0.95, DESERT=1.0, WATER=0.6),
 "CAVALRY":  dict(PLAIN=1.15, HILL=0.95, MOUNTAIN=0.7, FOREST=0.8, MARSH=0.7, RIVER=0.9, DESERT=1.1, WATER=0.0),
 "ARCHER":   dict(PLAIN=1.0, HILL=1.05, MOUNTAIN=0.95, FOREST=0.8, MARSH=0.9, RIVER=1.0, DESERT=1.0, WATER=0.6),
 "NAVY":     dict(PLAIN=0.8, HILL=0.75, MOUNTAIN=0.7, FOREST=0.75, MARSH=0.85, RIVER=1.15, DESERT=0.7, WATER=1.25),
 "SIEGE":    dict(PLAIN=0.5, HILL=0.5, MOUNTAIN=0.5, FOREST=0.5, MARSH=0.5, RIVER=0.5, DESERT=0.5, WATER=0.0),
}
FRONTAGE = {"VERY_WIDE": 30000, "WIDE": 16000, "NORMAL": 8000, "NARROW": 4000, "VERY_NARROW": 1500}
# 사기
MOR_ADV = 3; K_MLOSS = 240; K_MGAIN = 80; RELIEF = 0.8
WAVER, ROUT = 40, 20
WAVER_TAKE, WAVER_DESERT = 1.10, 0.01
CONF_GIVE, CONF_TAKE = 0.8, 1.2
ARCHER_MELEE, ARCHER_EXPOSED = 0.85, 1.10
# 읽기
K_READ, READ_CAP = 0.008, 0.35
# 퇴각 (v1.1)
VOL_RET_LOSS, ROUT_RET_LOSS = 0.05, 0.15   # 퇴각 성공 손실 (자발 / 패주)
RET_FAIL_TAKE = 1.15                       # 자발 퇴각 실패 다음 날 받는 피해 배율 (행군대형과 별도)
RET_FAIL_MOR = 5                           # 자발 퇴각 실패 사기 하락

def cmd_eff(cmd, deps=()):
    return cmd + min(6, 0.15 * sum(max(0, d - cmd) for d in deps))

def tactics_for(troop, frontage, form="LINE", terrain="PLAIN"):
    t = ["ASSAULT", "HOLD"]
    if (troop == "CAVALRY" or form == "WEDGE") and terrain not in ("MOUNTAIN", "FOREST", "MARSH") and frontage not in ("VERY_NARROW",):
        t.append("CHARGE")
    if troop == "ARCHER" or (troop == "NAVY" and terrain in ("RIVER", "WATER")):
        t.append("VOLLEY")
    if frontage not in ("NARROW", "VERY_NARROW"):
        t.append("FLANK")
    return t

class Unit:
    def __init__(s, cmd, troops, troop="INFANTRY", valor=70, cha=60, wit=60, morale=70, training=60, apt=1,
                 form="LINE", deps=(), high=False, trait_atk=1.0, trait_def=1.0, w=None, tacs=None):
        s.L = cmd_eff(cmd, deps); s.troops = float(troops); s.start = troops; s.troop = troop
        s.valor = valor; s.cha = cha; s.wit = wit; s.morale = morale; s.training = training; s.apt = apt
        s.form = form; s.high = high; s.ta = trait_atk; s.td = trait_def; s.w = w; s.tacs = tacs
        s.fate = None; s.policy = None; s.ent = 0; s.conf = 0; s.flank = False; s.lost = 0.0; s.routed = False
        s.vol_ret = None; s.ret_fail = False; s.xtake = 1.0; s.ret_tries = 0; s.ret_fails = 0

def damage(a, b, ta, tb, terrain, frontage, rng, first_day_bonus=1.0):
    """a 가 b 에게 주는 하루 피해(병력)."""
    front = min(a.troops, FRONTAGE[frontage])
    mt_a, mt_b = AS_MATRIX.get(ta, ta), AS_MATRIX.get(tb, tb)
    adv = ADV[M[mt_a][mt_b]]
    give = GIVE[ta]
    if ta == "CHARGE": give *= clamp(1 + 0.006 * (a.valor - 70), 0.85, 1.20)
    if a.troop == "ARCHER" and ta in ("ASSAULT", "CHARGE", "FLANK"): give *= ARCHER_MELEE
    if b.troop == "ARCHER" and ta in ("ASSAULT", "CHARGE"): give *= ARCHER_EXPOSED
    fa = FORM[a.form]; fb = FORM[b.form]
    give *= ARROW[fa[2] if ta == "VOLLEY" else fa[0]]
    take = TAKE[tb] * (2 - ARROW[fb[1]])
    if tb == "HOLD": take *= 1 - ENTRENCH_PER_DAY * min(b.ent, ENTRENCH_MAX)
    if tb == "VOLLEY" and mt_a in ("VOLLEY", "HOLD"): take *= VOLLEY_SAFE
    if b.flank: take *= FLANK_NEXT
    take *= b.xtake
    if b.high and terrain == "HILL": take *= 0.85
    if tb == "HOLD" and terrain == "MOUNTAIN": take *= 0.85
    stat = math.exp(K_CMD * clamp(a.L - b.L, -CMD_CAP, CMD_CAP))
    trn = (0.7 + 0.006 * a.training) * (1.15 - 0.003 * b.training)
    mor = 0.5 + 0.007 * a.morale
    if b.morale < WAVER: take *= WAVER_TAKE
    if a.conf: give *= CONF_GIVE
    if b.conf: take *= CONF_TAKE
    ter = TER[a.troop][terrain]
    return front * R0 * stat * adv * give * take * trn * mor * APT[a.apt] * ter * a.ta / b.td \
        * first_day_bonus * rng.uniform(0.9, 1.1)

BEATS = {t: [k for k in M if M[k][t] == 1] for t in M}
def pick(u, avail, rng, op_last=None):
    if u.conf: return "HOLD"
    if getattr(u, "policy", None) == "adapt" and op_last:
        # 상대가 어제 낸 수를 이기는 수 60%, 나머지 무작위
        good = [t for t in avail if M[t].get(AS_MATRIX.get(op_last, op_last), 0) == 1]
        if not good: good = [t for t in avail if M[t].get(AS_MATRIX.get(op_last, op_last), 0) == 0]
        if good and rng.random() < 0.6: return rng.choice(good)
    if u.w:
        ks = [k for k in avail if k in u.w]; return rng.choices(ks, [u.w[k] for k in ks])[0]
    return rng.choice(avail)

def read_adjust(me, op, mine_av, op_av, op_real, rng, read_bonus=0.0):
    p = clamp(K_READ * (me.wit - op.wit), 0, READ_CAP) + read_bonus
    if p <= 0 or rng.random() >= p: return None
    others = [t for t in op_av if t != op_real]
    fake = rng.choice(others) if others else op_real
    cands = list(mine_av); rng.shuffle(cands)
    r_, f_ = AS_MATRIX.get(op_real, op_real), AS_MATRIX.get(fake, fake)
    return max(cands, key=lambda t: (M[t][r_] + M[t][f_], min(M[t][r_], M[t][f_])))

def wants_retreat(u):
    return u.routed or (u.vol_ret is not None and u.morale < u.vol_ret)

def fight(A, B, rng, terrain="PLAIN", frontage="VERY_WIDE", maxday=60, food_days=None, verbose=False):
    """v1.1 하루 순서 (05 1.7): 전술 선택 → 9-7 교전 → 9-8 사기 → 9-9 퇴각 판정.
    패주(사기 < 20)한 부대는 다음 날 퇴각 전술로 교전한 뒤 퇴각 판정(실패 = 궤멸).
    자발 퇴각(vol_ret 사기 기준) 실패 시 다음 날 행군대형 + 받는 피해 ×RET_FAIL_TAKE + 사기 −RET_FAIL_MOR, 재시도."""
    avA = A.tacs or tactics_for(A.troop, frontage, A.form, terrain)
    avB = B.tacs or tactics_for(B.troop, frontage, B.form, terrain)
    lastA = lastB = None
    for u in (A, B): u.base_form = u.form
    for day in range(1, maxday + 1):
        # 퇴각 실패 다음 날 불리
        for u in (A, B):
            if u.ret_fail: u.form = "MARCH"; u.xtake = RET_FAIL_TAKE
            else: u.form = u.base_form; u.xtake = 1.0
        rA, rB = wants_retreat(A), wants_retreat(B)
        ta = "RETREAT" if rA else pick(A, avA, rng, lastB)
        tb = "RETREAT" if rB else pick(B, avB, rng, lastA)
        if not A.conf and not rA:
            r = read_adjust(A, B, avA, avB, tb, rng); ta = r or ta
        if not B.conf and not rB:
            r = read_adjust(B, A, avB, avA, ta, rng); tb = r or tb
        fA, fB = min(A.troops, FRONTAGE[frontage]), min(B.troops, FRONTAGE[frontage])
        dA = damage(A, B, ta, tb, terrain, frontage, rng)
        dB = damage(B, A, tb, ta, terrain, frontage, rng)
        for atk, df, t1, t2 in ((A, B, ta, tb), (B, A, tb, ta)):
            if t1 == "CHARGE" and M[t1][AS_MATRIX.get(t2, t2)] >= 0 and not df.conf:
                p = clamp(0.20 - 0.006 * (df.L - 50) - 0.004 * (df.training - 50), 0.03, 0.85)
                if rng.random() < p: df.conf = 2
        dA = min(dA, B.troops); dB = min(dB, A.troops)
        B.troops -= dA; A.troops -= dB; B.lost += dA; A.lost += dB
        for me, op, tm, to, recv, gave, fm, fo in ((A, B, ta, tb, dB, dA, fA, fB), (B, A, tb, ta, dA, dB, fB, fA)):
            mt, mo = AS_MATRIX.get(tm, tm), AS_MATRIX.get(to, to)
            loss = K_MLOSS * recv / max(1, fm)
            if me.troops > FRONTAGE[frontage]: loss *= RELIEF
            dm = MOR_ADV * M[mt][mo] - loss + K_MGAIN * gave / max(1, fo) + (me.cha - 50) / 25
            if food_days is not None and food_days - day < 5: dm -= 2
            me.morale = clamp(me.morale + dm, 0, 100)
            if me.morale < WAVER:
                d = me.troops * WAVER_DESERT; me.troops -= d; me.lost += d
        for me, tm in ((A, ta), (B, tb)):
            me.ent = me.ent + 1 if tm == "HOLD" else 0
        A.flank = (tb == "FLANK" and M["FLANK"][AS_MATRIX.get(ta, ta)] > 0)
        B.flank = (ta == "FLANK" and M["FLANK"][AS_MATRIX.get(tb, tb)] > 0)
        for me in (A, B):
            if me.conf: me.conf -= 1
            me.ret_fail = False
        lastA, lastB = ta, tb
        # 9-9 퇴각 판정
        gone = {}
        for me, tm, to in ((A, ta, tb), (B, tb, ta)):
            if me.troops < 1:
                me.lost += me.troops; me.troops = 0; me.fate = "DESTROYED"; gone[id(me)] = True; continue
            if tm != "RETREAT": continue
            me.ret_tries += 1
            if rng.random() < p_retreat(me, to, routed=me.routed):
                d = me.troops * (ROUT_RET_LOSS if me.routed else VOL_RET_LOSS)
                me.troops -= d; me.lost += d; me.fate = "RETREAT"; gone[id(me)] = True
            elif me.routed:
                me.lost += me.troops; me.troops = 0; me.fate = "DESTROYED"; gone[id(me)] = True
            else:
                me.ret_fails += 1; me.ret_fail = True; me.morale = clamp(me.morale - RET_FAIL_MOR, 0, 100)
        # 패주 표시 (다음 날 강제 퇴각)
        for me in (A, B):
            if id(me) not in gone and me.morale < ROUT: me.routed = True
        if verbose:
            print(f"D{day:2d} A:{ta:8s} B:{tb:8s} | A병 {A.troops:7.0f} 사기 {A.morale:5.1f} | B병 {B.troops:7.0f} 사기 {B.morale:5.1f} {A.fate} {B.fate}")
        ga, gb = id(A) in gone, id(B) in gone
        if ga or gb:
            if ga and gb: return 0, day
            return (1 if gb else -1), day
    return 0, maxday

RET_BASE = 0.85
RET_OP = {"CHARGE": -0.20, "FLANK": -0.15, "HOLD": 0.15, "VOLLEY": 0.05, "ASSAULT": 0.0, "RETREAT": 0.15, "STRATAGEM": 0.15}
def p_retreat(u, op_tac, routed=False, rear=False, trait=0.0):
    p = RET_BASE + 0.006 * (u.L - 60) + (0.15 if u.troop == "CAVALRY" else 0) + 0.10 * FORM[u.form][3] \
        + RET_OP.get(op_tac, 0) - (0.25 if u.conf else 0) - (0.10 if routed else 0) + (0.30 if rear else 0) + trait
    return clamp(p, 0.05, 0.95)

def unit_power(u, frontage="VERY_WIDE", ref_cmd=60):
    """estimate() 용 전력 지수."""
    f = FRONTAGE[frontage]; front = min(u.troops, f); res = max(0, u.troops - f)
    return (front + 0.35 * res) * math.exp(2 * K_CMD * (u.L - ref_cmd)) * APT[u.apt] \
        * (0.7 + 0.006 * u.training) * (1.15 - 0.003 * u.training) ** -1 * (0.5 + 0.007 * u.morale)

def run(mkA, mkB, n=3000, seed=1, **kw):
    rng = random.Random(seed); w = l = d = 0; days = 0; la = lb = 0; dest = 0; wl = ll = 0; tries = fails = 0
    for _ in range(n):
        A, B = mkA(), mkB(); r, dd = fight(A, B, rng, **kw)
        w += r > 0; l += r < 0; d += r == 0; days += dd
        la += A.lost / A.start; lb += B.lost / B.start
        dest += (A.fate == "DESTROYED") + (B.fate == "DESTROYED")
        tries += A.ret_tries; fails += A.ret_fails
        if r != 0:
            W_, L_ = (A, B) if r > 0 else (B, A); wl += W_.lost / W_.start; ll += L_.lost / L_.start
    return dict(win=w / n, lose=l / n, draw=d / n, days=days / n, lossA=la / n, lossB=lb / n, destroyed=dest / max(1, w + l), wloss=wl / max(1, w + l), lloss=ll / max(1, w + l), ret_fail_rate=fails / max(1, tries), destA=None)
