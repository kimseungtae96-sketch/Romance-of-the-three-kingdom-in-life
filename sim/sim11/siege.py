# 11 문서 4장 공성 공식 검증 (v1.1: 공성 계략 FLOOD·FIRE·DISRUPT, 지진, 성벽 구간 기록)
import math, random, sys
sys.path.insert(0, ".")
import field as F
from field import clamp

WALL_MAX = {"L": 2000, "M": 1500, "S": 1000, "GATE_SITE": 2500, "FORT": 1500, "BANDIT": 600}
GATE_MAX = {"L": 800, "M": 600, "S": 400}
WALL_FRONT = {"L": 10000, "M": 7000, "S": 4000, "GATE_SITE": 3000, "FORT": 5000, "BANDIT": 3000}
# 1000명당 하루 구조물 피해
RATE_WALL = {"CATAPULT": 10, "TOWER": 3, "RAM": 2, "INFANTRY": 1.5, "ARCHER": 0.5, "CAVALRY": 0.5, "NAVY": 0.5}
RATE_GATE = {"RAM": 12, "CATAPULT": 4, "TOWER": 1, "INFANTRY": 2, "ARCHER": 0.5, "CAVALRY": 0.5, "NAVY": 0.5}
K_DEF_FIRE = 0.012   # 수비병(성벽 위) 1명당 공격측 일일 손실 계수
K_ATK_FIRE = 0.002   # 성벽 공격·성문 공격 중 공격측이 수비병에게 주는 손실 계수
K_ESC_ATK, K_ESC_DEF = 0.045, 0.02
WALL_BONUS = 1.5     # 수비 배율 = 1 + 1.5 × 성벽 잔존율
# 공격 전술 × 수비 전술: (공격측 손실 배율, 구조물 피해 배율, 수비측 손실 배율)
MATRIX = {
 "BOMBARD":  {"DEFEND": (1.0, 1.0, 1.0), "SHOOT": (1.5, 1.0, 1.2), "REPAIR": (0.7, 1.0, 1.0), "COUNTERFIRE": (1.0, 0.8, 1.0)},
 "BREACH":   {"DEFEND": (1.0, 1.0, 1.0), "SHOOT": (1.6, 1.0, 1.2), "REPAIR": (0.7, 1.0, 1.0), "COUNTERFIRE": (1.0, 0.7, 1.0)},
 "ESCALADE": {"DEFEND": (1.0, 0, 1.0), "SHOOT": (1.4, 0, 1.1), "REPAIR": (0.6, 0, 1.3), "COUNTERFIRE": (1.0, 0, 1.0)},
 "BLOCKADE": {"DEFEND": (1.0, 0, 1.0), "SHOOT": (1.5, 0, 1.0), "REPAIR": (1.0, 0, 1.0), "COUNTERFIRE": (1.0, 0, 1.0)},
}
ESC_SUCCESS_MOD = {"DEFEND": 0.0, "SHOOT": -0.10, "REPAIR": 0.10, "COUNTERFIRE": 0.0}

SIEGE_MOR, SIEGE_MOR_BLOCK, FOOD0_MOR = 0.3, 0.8, 8
ATT_MLOSS = 150
# ---- v1.1 공성 계략 (04 v0.2.1 7.2.1 scheme_check SIEGE 맥락, 값은 misc11 과 같은 키) ----
from misc11 import p_scheme
from misc11 import SCH_F_ENGINE as SCH_F_ENGINE_KEYS
SIEGE_SCH_COOLDOWN = {"FIRE": 10, "DISRUPT": 15, "FLOOD": 30}      # 성공 뒤 재사용 대기 (일)
SIEGE_SCH_FAIL_COOLDOWN = {"FIRE": 3, "DISRUPT": 3, "FLOOD": 10}  # 실패 뒤 재시도 대기 (일)
SIEGE_DISRUPT_MOR = 3
WALL_BANDS = (0.75, 0.50, 0.25)   # 성벽 잔존율 4구간 경계

def p_siege_scheme(kind, wit, def_wit, season=None, siege_day=0, trigger=False, wall_ratio=1.0, granary=False):
    fc = dict(season=season, siege_days=siege_day, event_boost=trigger, wall_ratio=wall_ratio, granary=granary)
    return p_scheme(kind, wit, def_wit, "SIEGE", fc)

def band(r):
    return sum(r < b for b in WALL_BANDS)   # 0 견고 ~ 3 붕괴 직전

def sabs(L): return math.exp(F.K_CMD * (L - 60))

class City:
    def __init__(s, size="M", garrison=8000, L=70, admin=60, training=60, morale=70, food_days=90,
                 fid=60, cour=60, prud=50, wall_ratio=1.0, repair_trait=1.0, wall_taken=1.0):
        s.size = size; s.wmax = WALL_MAX[size]; s.wall = s.wmax * wall_ratio
        s.gmax = GATE_MAX.get(size, 0); s.gate = s.gmax; s.G = float(garrison); s.G0 = garrison
        s.L = L; s.admin = admin; s.training = training; s.morale = morale; s.food = food_days
        s.fid, s.cour, s.prud = fid, cour, prud; s.breached = False; s.rt = repair_trait; s.wt = wall_taken

class AUnit:
    def __init__(s, kind, troops, L=70, training=60, morale=70, apt=1, valor=70):
        s.kind = kind; s.troops = float(troops); s.start = troops; s.L = L; s.training = training
        s.morale = morale; s.apt = apt; s.valor = valor

def p_escalade(city, att_total, has_tower, vanguard_valor, def_tac):
    p = 0.02 + 0.45 * (1 - city.wall / city.wmax) + (0.10 if has_tower else 0) \
        + 0.02 * clamp(att_total / max(1, city.G) - 2, -2, 3) + 0.005 * (vanguard_valor - 70) \
        - 0.003 * (city.morale - 50) + ESC_SUCCESS_MOD[def_tac]
    return clamp(p, 0.03, 0.85)

def p_surrender(city, parley=0.0, relief=False):
    if city.morale >= 30 and city.food > 0: return 0.0
    p = 0.03 + 0.01 * (30 - city.morale) + (0.15 if city.food <= 0 else 0) + parley \
        - 0.004 * (city.fid - 50) - 0.003 * (city.cour - 50) + 0.002 * (city.prud - 50) - (0.15 if relief else 0)
    return clamp(p, 0.0, 0.9)

def siege(city, units, plan, rng, maxday=200, def_policy="mixed", verbose=False, schemes=None, quake=None, log=None, counter=None):
    """plan: 'assault' (강공) / 'blockade' (포위). 결과: (함락 여부, 일수, 사유)"""
    att_lost = 0.0; amor = max(u.morale for u in units); was_breached = False
    cool = {}; last_band = band(city.wall / city.wmax)
    # v1.2 (05 C19): 수비측 역공 COUNTERFIRE. counter = (수비 책략, 공격 총대장 책략, 계절, 성공 뒤 대기, 실패 뒤 대기)
    c_ready = 1; disabled = {}
    if log is not None: log.setdefault('band_days', [])
    for day in range(1, maxday + 1):
        att_total = sum(u.troops for u in units); lost_before = att_lost
        if att_total < 1: return False, day, "공격측 소멸", att_lost
        # 수비 전술
        if def_policy == "mixed":
            dt = rng.choices(["DEFEND", "SHOOT", "REPAIR"], [5, 3, 2])[0]
        else: dt = def_policy
        if counter and not city.breached and day >= c_ready:
            eng = [u for u in units if u.kind in ("CATAPULT", "RAM", "TOWER") and u.troops >= 1 and disabled.get(id(u), 0) <= day]
            if eng:
                dt = "COUNTERFIRE"
                tgt = max(eng, key=lambda u: (SCH_F_ENGINE_KEYS.get(u.kind, 0), u.troops))
                p = p_scheme("FIRE", counter[0], counter[1], "SIEGE_DEF", dict(season=counter[2], engines=[tgt.kind]))
                if rng.random() < p:
                    disabled[id(tgt)] = day + 3; tgt.troops *= 0.90
                    c_ready = day + counter[3]
                    if log is not None: log.setdefault("COUNTER", []).append(day)
                else:
                    c_ready = day + counter[4]
        if quake and day == quake[0]:
            city.wall = max(0, city.wall - round(city.wmax * quake[1]))
        sch_unit = None
        if schemes and not city.breached:
            for (kind, wit, def_wit, smod, start, trig) in schemes:
                if day >= start and cool.get(kind, 0) <= day:
                    inf = [u for u in units if u.kind == "INFANTRY" and u.troops >= 1]
                    if not inf: break
                    sch_unit = inf[0]
                    p = p_siege_scheme(kind, wit, def_wit, smod, day, trig, city.wall / city.wmax)
                    if rng.random() < p:
                        k = 1 + (wit - 70) / 100
                        if kind == "FLOOD":
                            city.wall = max(0, city.wall - city.wmax * 0.06 * k); city.food -= city.food * 0.15 * k; city.morale -= 5
                        elif kind == "FIRE":
                            city.gate = max(0, city.gate - city.gmax * 0.10 * k); city.food -= city.food * 0.08 * k
                        elif kind == "DISRUPT":
                            city.morale -= SIEGE_DISRUPT_MOR * k
                        cool[kind] = day + SIEGE_SCH_COOLDOWN[kind]
                        if log is not None: log.setdefault(kind, []).append(day)
                    else:
                        cool[kind] = day + SIEGE_SCH_FAIL_COOLDOWN[kind]
                    break
        wf = 1 + WALL_BONUS * city.wall / city.wmax
        front_def = min(city.G, WALL_FRONT[city.size])
        dmg_wall = dmg_gate = def_loss = 0.0; escal = []
        if city.breached:
            # 시가전: 야전 공식, 정면폭 보통, 수비측 받는 피해 ×0.85 (견수 고정 아님 — 단순화: 수비 견수)
            main = max(units, key=lambda u: u.troops)
            A = F.Unit(main.L, att_total, training=main.training, morale=main.morale)
            D = F.Unit(city.L, city.G, training=city.training, morale=city.morale)
            ta = rng.choice(["ASSAULT", "HOLD", "FLANK"]); tb = rng.choice(["ASSAULT", "HOLD"])
            dA = F.damage(A, D, ta, tb, "PLAIN", "NORMAL", rng) * 0.85
            dD = F.damage(D, A, tb, ta, "PLAIN", "NORMAL", rng)
            city.G -= dA; att_lost += dD
            for u in units: u.troops -= dD * u.troops / att_total
            city.morale -= 4 + 240 * dA / max(1, min(city.G + dA, 8000)) * 0.5
        else:
            for u in units:
                if u is sch_unit: continue
                tac = u.tac(city) if callable(getattr(u, "tac", None)) else plan_tac(u, city, plan)
                m = MATRIX[tac][dt]
                share = u.troops / att_total
                loss = 0.0
                if tac in ("BOMBARD", "BREACH"):
                    rate = (RATE_WALL if tac == "BOMBARD" else RATE_GATE)[u.kind]
                    if disabled.get(id(u), 0) > day: rate = 0
                    d = u.troops / 1000 * rate * sabs(u.L) * F.APT[u.apt] * (0.7 + 0.006 * u.training) * m[1]
                    if tac == "BOMBARD": dmg_wall += d * city.wt
                    else: dmg_gate += d
                    loss = front_def * share * K_DEF_FIRE * wf * math.exp(F.K_CMD * (city.L - u.L)) * m[0]
                    def_loss += u.troops * K_ATK_FIRE * sabs(u.L) / wf * m[2]
                elif tac == "ESCALADE":
                    escal.append(u)
                    loss = front_def * share * K_DEF_FIRE * wf * 3 * math.exp(F.K_CMD * (city.L - u.L)) * m[0]
                    def_loss += min(u.troops, WALL_FRONT[city.size]) * K_ESC_DEF * sabs(u.L) / wf * m[2]
                elif tac == "BLOCKADE":
                    loss = city.G * 0.001 * share * m[0]
                loss *= rng.uniform(0.9, 1.1); loss = min(loss, u.troops)
                u.troops -= loss; att_lost += loss
            city.wall = max(0, city.wall - dmg_wall * rng.uniform(0.9, 1.1))
            city.gate = max(0, city.gate - dmg_gate * rng.uniform(0.9, 1.1))
            if dt == "REPAIR":
                rep = (10 + 0.5 * city.admin) * city.rt
                city.wall = min(city.wmax, city.wall + rep); city.gate = min(city.gmax, city.gate + rep / 3)
            city.G = max(0, city.G - def_loss * rng.uniform(0.9, 1.1))
            if escal:
                tot = sum(u.troops for u in escal)
                p = p_escalade(city, att_total, any(u.kind == "TOWER" for u in units), max(u.valor for u in escal), dt)
                if rng.random() < p: city.breached = True; city.morale -= 10
                else: city.morale += 2
            b = band(city.wall / city.wmax)
            if log is not None and b > last_band: log['band_days'].append((b, day))
            last_band = b
            if city.gate <= 0 or city.wall <= 0:
                if not city.breached: city.morale -= 10
                city.breached = True
            blockade = any(plan_tac(u, city, plan) == "BLOCKADE" for u in units) and att_total >= 1.5 * city.G
            city.morale -= SIEGE_MOR_BLOCK if blockade else SIEGE_MOR
        lost_today = att_lost - lost_before
        amor += -ATT_MLOSS * lost_today / max(1, att_total) + (3 if city.breached and not was_breached else 0)
        was_breached = city.breached
        if amor < F.ROUT: return False, day, "공격측 사기 붕괴(포위 해제)", att_lost
        city.food -= 1
        if city.food <= 0: city.morale -= FOOD0_MOR
        city.morale = clamp(city.morale, 0, 100)
        if city.G < 1: return True, day, "수비병 0", att_lost
        if rng.random() < p_surrender(city): return True, day, "항복", att_lost
        if verbose: print(day, round(city.wall), round(city.gate), round(city.G), round(city.morale), round(att_total))
    return False, maxday, "시간 초과", att_lost

def plan_tac(u, city, plan):
    if plan == "blockade": return "BLOCKADE"
    if u.kind == "CATAPULT": return "BOMBARD"
    if u.kind == "RAM": return "BREACH" if city.gate > 0 else "BOMBARD"
    if u.kind == "TOWER": return "ESCALADE"
    if u.kind == "INFANTRY":
        return "ESCALADE" if city.wall / city.wmax <= 0.5 else "BOMBARD"
    return "BOMBARD"

def run(mk_city, mk_units, plan, n=2000, seed=5, **kw):
    rng = random.Random(seed); fell = 0; days = 0; al = 0; gl = 0; why = {}; logs = []
    for _ in range(n):
        c = mk_city(); us = mk_units(); start = sum(u.troops for u in us)
        lg = {}; ok, d, r, lost = siege(c, us, plan, rng, log=lg, **kw); logs.append(lg)
        fell += ok; days += d; al += lost / start; gl += 1 - max(0, c.G) / c.G0; why[r] = why.get(r, 0) + 1
    return dict(fall=fell / n, days=days / n, att_loss=al / n, def_loss=gl / n, why={k: v / n for k, v in why.items()}, logs=logs)
