# 장수 하루 판단 검증 — 02 6.1 효용식에 12 가중치를 넣어 도시 1곳의 장수들을 2년 돌린다.
# 12 문서 6.3 표의 출처. 실행: python -X utf8 -I v_agent.py (결과: out_agent.md)
#
# 단순화 (02 전체가 아니라 효용 척도를 검증하는 데 필요한 부분만):
#  - 행동: 대기·휴식·수련·내정(7종)·임무 수행·방문·연회·소문 수집 / 재야: 유람·생계·은둔·임관 청원 / 이탈: 하야·출분
#  - 한 도시(같은 노드)라서 이동 비용은 0. 원격 후보는 쓰지 않는다.
#  - 관계·기억은 장수 쌍마다 고정 호감값. 07 변화 규칙은 넣지 않았다.
import sys, math, random
sys.path.insert(0, ".")
from econ import V, MX, City, ability, crowd, SEASON_OF_MONTH, salary
from v_city import needs as city_needs, MAIN_SUB

AX = ["amb", "fid", "cou", "pru", "gre", "soc", "prd"]
NEEDS = ["honor", "wealth", "power", "safety", "bond", "cause"]
NT = MX["욕구 정의표 (NeedDef)"]
TAGW = MX["태그 × 성격 축 가중 W_TAG[tag][axis]"]
G = V["G_UNIT"]
SYM = {"++": 2 * G, "+": G, "0": 0, "−": -G, "−−": -2 * G}

# 02 6.2 태그 부호
SIGN = {
    "MARTIAL": {"cou": 1}, "STUDY": {"pru": 1}, "SOCIAL": {"soc": 1}, "WEALTH": {"gre": 1}, "SPEND": {"gre": -1, "soc": 1},
    "GLORY": {"amb": 1, "prd": 1}, "POWER": {"amb": 1}, "DANGER": {"cou": 1, "pru": -1}, "COVERT": {"fid": -1, "pru": 1, "prd": -1},
    "BETRAY": {"amb": 1, "fid": -1, "gre": 1}, "DUTY": {"fid": 1, "pru": 1}, "REST": {"cou": -1, "pru": 1},
    "TRAVEL": {"pru": -1, "soc": 1}, "CONTEST": {"cou": 1, "prd": 1}, "AGGRESSION": {"amb": 1, "cou": 1, "pru": -1, "prd": 1},
    "SECLUSION": {"amb": -1, "soc": -1}, "BENEVOLENCE": {"fid": 1, "gre": -1}, "MENIAL": {"prd": -1},
}
IDEAL_SIGN = {"STUDY": {"HERMIT": 1}, "WEALTH": {"PRAGMATIC": 1}, "POWER": {"HEGEMON": 1, "HERMIT": -1}, "BETRAY": {"HAN": -1},
              "DUTY": {"HAN": 1, "HERMIT": -1}, "AGGRESSION": {"HEGEMON": 1}, "SECLUSION": {"HERMIT": 1},
              "BENEVOLENCE": {"HAN": 1, "LOCAL": 1}}

# 행동: 태그, 욕구 기호(공 재 권 안 유 대), 소요 일수
ACTS = {
    "ai_wait":      (["REST"], "0 0 0 + 0 0", 1),
    "grw_rest":     (["REST"], "0 0 0 ++ 0 0", 5),        # v0.2: life_rest → grw_rest, 06 7장 5일
    "grw_drill":    (["MARTIAL"], "+ 0 0 0 0 0", 5),      # v0.2: trn_drill → grw_drill(무용), 06 7장 5일
    "grw_scheme":   (["STUDY"], "+ 0 0 0 0 0", 5),        # v0.2: trn_drill(책략 지정) → grw_scheme, 06 7장 5일
    "dom_work":     (["DUTY"], "+ 0 0 0 0 +", 10),
    "ord_execute":  (["DUTY"], "+ 0 0 0 0 0", 10),
    "soc_visit":    (["SOCIAL"], "0 0 0 0 ++ 0", 1),
    "soc_feast":    (["SOCIAL", "SPEND", "GLORY"], "+ − 0 0 ++ 0", 1),
    "life_rumor":   (["SOCIAL"], "0 0 0 + + 0", 3),
    "life_wander":  (["TRAVEL", "SOCIAL"], "+ 0 0 − + +", 8),
    "life_labor":   (["WEALTH", "MENIAL"], "0 ++ 0 + 0 0", 10),
    "life_seclude": (["SECLUSION", "STUDY"], "0 0 0 ++ − ++", 60),
    "per_enlist":   (["DUTY", "SOCIAL"], "+ + + + 0 +", 3),
    "brk_resign":   ([], "0 − −− + − +", 0),
    "brk_defect":   (["BETRAY", "TRAVEL"], "0 + + 0 + +", 0),
}
CATEGORY = {"ai_wait": "휴식·대기", "grw_rest": "휴식·대기", "grw_drill": "수련", "grw_scheme": "수련", "dom_work": "직무",
            "ord_execute": "직무", "soc_visit": "교류", "soc_feast": "교류", "life_rumor": "교류", "life_wander": "유람",
            "life_labor": "생계", "life_seclude": "은둔", "per_enlist": "직무", "brk_resign": "이탈", "brk_defect": "이탈"}

H, Mv, L = 0.6, 0.0, -0.6
ARCH = {  # 02 3.5 원형 (H=80, M=50, L=20 → p̂ = 0.6, 0, −0.6), 능력 경향
    "충직한 무인": (dict(amb=L, fid=H, cou=H, pru=Mv, gre=L, soc=Mv, prd=Mv), "HAN", dict(cmd=72, war=82, wit=45, adm=45, cha=55)),
    "야심가":     (dict(amb=H, fid=L, cou=Mv, pru=Mv, gre=Mv, soc=Mv, prd=H), "HEGEMON", dict(cmd=70, war=65, wit=65, adm=60, cha=65)),
    "청렴한 관리": (dict(amb=L, fid=H, cou=L, pru=H, gre=L, soc=Mv, prd=Mv), "HAN", dict(cmd=45, war=35, wit=65, adm=80, cha=65)),
    "기회주의자":  (dict(amb=Mv, fid=L, cou=L, pru=Mv, gre=H, soc=H, prd=L), "PRAGMATIC", dict(cmd=50, war=45, wit=62, adm=62, cha=62)),
    "호방한 협객":  (dict(amb=Mv, fid=Mv, cou=H, pru=L, gre=L, soc=H, prd=Mv), "LOCAL", dict(cmd=60, war=75, wit=45, adm=40, cha=70)),
    "은둔 명사":   (dict(amb=L, fid=Mv, cou=L, pru=H, gre=L, soc=L, prd=H), "HERMIT", dict(cmd=50, war=30, wit=85, adm=70, cha=60)),
    "신중한 책사":  (dict(amb=Mv, fid=Mv, cou=L, pru=H, gre=Mv, soc=Mv, prd=Mv), "PRAGMATIC", dict(cmd=55, war=35, wit=80, adm=65, cha=55)),
    "자존심 센 맹장": (dict(amb=Mv, fid=Mv, cou=H, pru=L, gre=Mv, soc=L, prd=H), "HEGEMON", dict(cmd=75, war=85, wit=40, adm=35, cha=45)),
}


def clamp(x, a, b):
    return a if x < a else b if x > b else x


class Off:
    def __init__(self, oid, arch, rng, status="OFFICER", rank=1):
        p, ideal, st = ARCH[arch]
        self.id, self.arch, self.rng = oid, arch, rng
        self.p = {k: clamp(v + rng.uniform(-0.1, 0.1), -1, 1) for k, v in p.items()}
        self.ideal = ideal
        self.s = {k: clamp(v + rng.gauss(0, 5), 20, 99) for k, v in st.items()}
        self.need = {n: rng.uniform(40, 70) for n in NEEDS}
        self.fatigue = 10.0
        self.gold = 60.0
        self.status = status
        self.rank = rank
        self.loyalty = 60.0
        self.aff_r = rng.uniform(10, 50)
        self.tru_r = rng.uniform(10, 50)
        self.gap = 0.0
        self.pay_ratio = 1.0
        self.mem_ruler = 0.0
        self.task = None
        self.left = 0
        self.order = None
        self.d = 1.0
        self.exit_stage = 0
        self.next_dec = rng.randint(0, 9)
        self.log = {}
        self.refused = 0
        self.orders = 0
        self.cd = {}
        self.left_faction = None
        self.stage_hist = []
        self.loy_hist = []

    # --- 02 3.2 파생 성향 ---
    def pp(self, k):
        return max(0.0, self.p[k])

    def S_honor(self):
        w = V["W_SH"]
        return clamp(0.5 + 0.5 * (w["AMB"] * self.p["amb"] + w["PRD"] * self.p["prd"] + w["COU"] * self.p["cou"]), 0, 1)

    def sens(self, n):
        if n == "honor":
            s = 0.4 + 1.2 * self.S_honor()
        elif n == "wealth":
            s = 0.8 + 0.6 * self.p["gre"]
        elif n == "power":
            s = 0.7 + 0.6 * self.p["amb"]
        elif n == "safety":
            s = 0.8 + 0.4 * self.p["pru"] - 0.4 * self.p["cou"]
        elif n == "bond":
            s = 0.7 + 0.6 * self.p["soc"]
        else:
            s = {"HAN": 1.0, "HEGEMON": 0.8, "LOCAL": 0.8, "HERMIT": 0.9, "PRAGMATIC": 0.3}[self.ideal] + 0.4 * self.p["fid"]
        return clamp(s, V["SENS_MIN"], V["SENS_MAX"])

    def u(self, n):
        x = (100 - self.need[n]) / 100.0
        return self.sens(n) * x ** V["NEED_CURVE_EXP"]

    def RA(self):
        return clamp(V["RA_BASE"] + V["W_RA_PRU"] * self.p["pru"] - V["W_RA_COU"] * self.p["cou"] + V["W_RA_SAFE"] * self.u("safety"),
                     V["RA_MIN"], V["RA_MAX"])

    def C0(self):
        w = V["W_C0"]
        return w["FID"] * self.p["fid"] + w["PRU"] * self.p["pru"] - w["AMB"] * self.p["amb"] - w["PRD"] * self.p["prd"]

    def tau(self):
        return max(V["TAU_MIN"], V["TAU_BASE"] * (1 - V["W_TAU_PRU"] * self.p["pru"]))

    def inertia(self):
        return V["INERTIA_BASE"] + V["W_IN_PRU"] * self.p["pru"]

    def pers(self, tags):
        if not tags:
            return 1.0
        tot = 0.0
        for t in tags:
            w = TAGW[t]["축 가중"]
            a = sum(w * sg * self.p[ax] for ax, sg in SIGN[t].items())
            a += V["W_IDEAL"] * IDEAL_SIGN.get(t, {}).get(self.ideal, 0)
            tot += a
        return max(V["PERS_MIN"], 1 + tot / len(tags))

    def resp(self):
        return V["W_DUTY_FID"] * self.pp("fid") + V["W_DUTY_LOY"] * self.loyalty / 100.0

    def C(self):
        w = V["W_C"]
        return clamp(self.C0() + w["LOY"] * self.loyalty / 100 + w["TRU"] * self.tru_r / 100 + w["AFF"] * self.aff_r / 100 + w["AUTH"] * 0.8, -1, 1)


def utility(o, act, ctx):
    tags, syms, days = ACTS[act]
    if act == "per_enlist" and o.ideal == "HERMIT":
        syms = "+ + + + 0 −−"
    g = [SYM[s] for s in syms.split()]
    core = V["B"].get(act, 0.0)                                 # 표에 없는 행동은 B = 0 (12 5.4)
    # 7장 제안 P7: 잃는 쪽(g < 0)은 절박도가 아니라 지금 가진 몫(충족도 × 민감도)에 비례
    core += V["W_NEED"] * sum((o.u(n) if g[i] >= 0 else o.sens(n) * o.need[n] / 100.0) * g[i] for i, n in enumerate(NEEDS))
    cost = 0.0
    if act == "dom_work":
        core += V["W_DUTY"] * ctx["duty"] * o.resp()
    if act == "ord_execute":
        core += V["W_ORDER"] * clamp(o.C(), 0, 1) * 0.8 * o.d + V["W_DUTY"] * ctx["duty"] * o.resp() * 0.5
    if act in ("grw_drill", "grw_scheme"):
        stat = "war" if act == "grw_drill" else "wit"
        core += V["W_OPP"] * clamp(10 / (o.s[stat] + 10), 0, 1)        # 잠재 = 현재 + 10 가정
    if act in ("soc_visit", "soc_feast"):
        core += V["W_REL"] * ctx["rel"]
    if act == "soc_feast":
        c = V["FEAST_COST"]["BASE"] + V["FEAST_COST"]["PER_GUEST"] * 4
        if o.gold < c:
            return None
        cost += V["W_C_GOLD"] * c / max(o.gold, 1)
    if act in ("ai_wait", "grw_rest"):
        core += V["W_FATIGUE_REST"] * o.fatigue / 100.0
    if act == "per_enlist":
        core += 0.6 * (ctx.get("lord_score", 0.3) + V["W_LS"]["IDEAL"] * (-0.6 if o.ideal == "HERMIT" else 0.1))
    if act == "brk_resign":
        core += 0.6 * o.u("cause") + 0.3 * o.pp("fid")
    if act == "brk_defect":
        core += V["W_LS"]["TREAT"] * ctx.get("alt", 0)
    cost += V["W_C_DAYS"] * days / V["COST_DAYS_NORM"]
    core -= V["W_COST"] * cost
    pers = o.pers(tags)
    U = core * pers if core >= 0 else core / pers          # 7장 제안 P5: 음수 효용에는 Pers 를 나눈다
    U += V["NOISE_AMP"] * o.tau() * o.rng.uniform(-1, 1)
    return U


# 출진 임무의 욕구 기호(공 재 권 안 유 대). 02 8.1 mil_campaign 은 "++ + + −− 0 ±" 인데, 12 P7(잃는 쪽 = 가진 몫 h_n)과 겹치면
# 안위 손실을 g 와 Risk·RA 로 두 번 센다(6.3 D 마지막 열). 이 검증은 7.1 P12 대로 위험을 Risk 항에서만 센다(안위 칸 0)
MIL_SYMS = "++ + + 0 0 0"
MIL_SYMS_02 = "++ + + −− 0 0"
PERSONAL = ["ai_wait", "grw_rest", "grw_drill", "grw_scheme", "soc_visit", "life_rumor"]


def refuse(o, risk, ctx_month):
    """02 10.1 R01: U_refuse > U_accept 이면 거부. 거부 결과 추정(처벌 기록)은 0.5 로 고정"""
    C = o.C()
    syms = (MIL_SYMS if risk > 0 else ACTS["ord_execute"][1]).split()     # 위험 임무 = 출진·토벌 (02 8.6 mil_campaign 의 g)
    fit = sum((o.u(n) if SYM[s] >= 0 else o.sens(n) * o.need[n] / 100.0) * SYM[s] for n, s in zip(NEEDS, syms)) - V["W_RISK"] * risk * o.RA()
    U_acc = V["W_ORDER"] * C * 0.8 + fit                                    # 임무 중요도 0.8
    ub = max(u for u in (utility(o, a, dict(duty=0.0, rel=0.3, alt=ctx_month.get("alt", 0), lord_score=0.4)) for a in PERSONAL) if u is not None)
    U_ref = (ub - V["W_REF_PUN"] * 0.5 * (1 + o.pp("pru"))
             + V["W_REF_SLIGHT"] * max(0.0, o.gap) * o.pp("prd")               # 홀대받는 자존 높은 장수
             + V["W_REF_DANGER"] * risk * o.RA() * (1 - o.pp("fid")))          # 의리 낮은 장수의 위험 임무
    return U_ref > U_acc


def choose(o, cands):
    um = max(u for _, u in cands)
    band = [(a, u) for a, u in cands if u >= um - V["SELECT_BAND"]]
    t = o.tau()
    w = [math.exp((u - um) / t) for _, u in band]
    r = o.rng.uniform(0, sum(w))
    for (a, u), wi in zip(band, w):
        r -= wi
        if r <= 0:
            return a, u
    return band[-1]


def recompute_loyalty(o, ctx):
    W, WI = V["W_L"], V["W_L_INST"]
    sw = sum(o.sens(n) for n in ("power", "wealth"))
    treat = (o.sens("power") * (o.need["power"] / 50 - 1) + o.sens("wealth") * (o.need["wealth"] / 50 - 1)) / sw
    tgt = (V["LOY_BASE"] + W["AFF"] * o.aff_r / 100 + W["TRU"] * o.tru_r / 100 + W["TREAT"] * treat
           - W["GAP"] * max(0, o.gap) - W["UNF"] * ctx.get("unfair", 0.1) + W["CAUSE"] * (o.need["cause"] / 50 - 1)
           + W["MEM"] * o.mem_ruler + W["TEN"] * 0.3 * o.pp("fid") - W["RISK"] * ctx.get("doom", 0.15) * o.sens("safety")
           + WI["PAY"] * (o.pay_ratio - 1) + WI["REWARD"] * ctx.get("reward", 0) + WI["POST"] * (1 if o.status == "GOVERNOR" else 0))
    step = V["LOY_STEP_BASE"] * (1 - V["W_L_FIDSTEP"] * o.pp("fid"))
    o.loyalty = clamp(o.loyalty + clamp(tgt - o.loyalty, -step, step), 0, 100)
    W2 = V["W_DP"]
    dp = clamp(W2["LOY"] * (1 - o.loyalty / 100) + W2["ALT"] * ctx.get("alt", 0) + W2["DANGER"] * o.u("safety") * ctx.get("doom", 0.15)
               + W2["GRUDGE"] * max(0, -o.mem_ruler) - W2["FID"] * o.pp("fid"), 0, 1)
    st = max([0] + [s for s in range(1, 6) if dp >= V["DP_T"][str(s)]])
    if st > o.exit_stage:
        st = min(st, o.exit_stage + (V["EXIT_JUMP_MAX"] if ctx.get("shock") else 1))
    o.exit_stage = st
    return dp


def simulate(arch_list, days=720, seed=1, scenario=None, n_extra_free=0):
    rng = random.Random(seed)
    city = City()
    offs = []
    for i, a in enumerate(arch_list):
        o = Off(i, a, random.Random(seed * 1000 + i), status="GOVERNOR" if i == 0 else "OFFICER", rank=3 if i == 0 else rng.choice([0, 1, 2]))
        offs.append(o)
    frees = [Off(100 + i, a, random.Random(seed * 1000 + 100 + i), status="FREE", rank=0) for i, a in enumerate(arch_list[:n_extra_free])]
    for f in frees:
        f.gold = 30
    allo = offs + frees
    rel = {(a.id, b.id): rng.uniform(-10, 50) for a in allo for b in allo if a is not b}
    ctx_month = {}
    for day in range(days):
        month = (day // 30) % 12
        season = SEASON_OF_MONTH[month]
        if day % 30 == 0:
            city.month_start(month, gov_cha=offs[0].s["cha"])
            ctx_month = dict(unfair=0.1, doom=0.15, reward=0, alt=0.0, shock=False)
            if scenario:
                scenario(day // 30, offs, ctx_month)
            for o in offs:
                if o.status in ("OFFICER", "GOVERNOR") and o.left_faction is None:
                    pay = salary(o.rank) * o.pay_ratio
                    o.gold += pay
                    o.need["wealth"] = clamp(o.need["wealth"] + 12 * o.pay_ratio - 15 * (1 - o.pay_ratio), 0, 100)
                    o.need["power"] = clamp(o.need["power"] + 3 + 2 * o.rank + (6 if o.status == "GOVERNOR" else 0), 0, 100)
                    recompute_loyalty(o, ctx_month)
                    o.stage_hist.append(o.exit_stage)
                    o.loy_hist.append(round(o.loyalty))
            for f in frees:
                f.gold = max(0, f.gold - V["EC_FREE_LIVING"])
                if f.gold <= 0:
                    f.need["wealth"] = clamp(f.need["wealth"] - 10, 0, 100)
            # 태수의 임무 하달 (9.5 단순판): 필요가 큰 작업을 적임자에게
            nd = city_needs(city, "BALANCED", 0)
            avail = [o for o in offs[1:] if o.status == "OFFICER" and o.left_faction is None and o.order is None]
            for k, v in sorted(nd.items(), key=lambda kv: -kv[1])[:3]:
                if v < V["T_ORDER_MIN"] or not avail:
                    continue
                ms, ss = MAIN_SUB[k]
                best = max(avail, key=lambda o: ability(o.s[ms], o.s[ss]) + 0.3 * o.tru_r / 100)
                avail.remove(best)
                best.orders += 1
                # R01: 수락 / 거부 (02 10.1 v0.2 — 홀대·위험 임무 항 포함)
                risk = ctx_month.get("order_risk", 0.0)
                if refuse(best, risk, ctx_month):
                    best.refused += 1
                    continue
                C = best.C()
                fit = sum(best.u(n) * SYM[s] for n, s in zip(NEEDS, ACTS["ord_execute"][1].split())) - V["W_RISK"] * risk * best.RA()
                d = clamp(V["D_BASE"] + V["W_D"]["C"] * C + V["W_D"]["FIT"] * fit - V["W_D"]["EXIT"] * best.exit_stage / 5, 0, 1)
                d *= (1 - V["W_FATIGUE_DIL"] * best.fatigue / 100)
                if best.exit_stage >= 2:
                    d = min(d, V["DILIGENCE_CAP_S2"])
                best.d = d
                best.order = (k, 20)
                best.next_dec = day
        nd = city_needs(city, "BALANCED", 0)
        for o in allo:
            if o.left_faction is not None:
                continue
            # 욕구 일일 변화
            o.need["honor"] -= NT["honor"]["DECAY/일"] * o.need["honor"]
            o.need["wealth"] -= NT["wealth"]["DECAY/일"] * o.need["wealth"]
            o.need["power"] -= (NT["power"]["DECAY/일"] + V["W_GAP_DECAY"] * max(0, o.gap) * (1 + V["W_GAP_PRIDE"] * o.p["prd"])) * o.need["power"]
            o.need["bond"] -= NT["bond"]["DECAY/일"] * o.need["bond"]
            o.need["safety"] += 0.10 * (90 - o.need["safety"])
            cause_t = 70 if o.status != "FREE" else 50
            if o.ideal == "HERMIT":
                cause_t = 30 if o.status != "FREE" else 75
            o.need["cause"] += 0.02 * (cause_t - o.need["cause"])
            for n in NEEDS:
                o.need[n] = clamp(o.need[n], 0, 100)
            # 진행
            if o.task:
                o.left -= 1
                act, k = o.task
                if act in ("dom_work", "ord_execute") and k:
                    ms, ss = MAIN_SUB[k]
                    dd = o.d if act == "ord_execute" else 1.0
                    city.work(k, ability(o.s[ms], o.s[ss]) * dd, 1, 1, season, offs[0].s["adm"])
                fd = V["FATIGUE_DAY"].get(act, 0)
                if isinstance(fd, dict):                           # grw_rest[CITY·FIELD] — 도시 안이므로 CITY
                    fd = fd["CITY"]
                o.fatigue = clamp(o.fatigue + fd, 0, 100)
                if act == "life_labor":
                    o.gold += V["LIFE_LABOR_GOLD"]["BASE"] + V["LIFE_LABOR_GOLD"]["STAT"] * max(o.s["adm"], o.s["war"])
                o.log[act] = o.log.get(act, 0) + 1
                if o.left <= 0:
                    tags, syms, dlen = ACTS[act]
                    scale = clamp(dlen / 10, 0.5, 2)
                    for n, s in zip(NEEDS, syms.split()):
                        o.need[n] = clamp(o.need[n] + V["NEED_GAIN"][s] * scale, 0, 100)
                    if act == "ord_execute":
                        o.order = None
                    if act == "soc_feast":
                        o.gold -= V["FEAST_COST"]["BASE"] + 4 * V["FEAST_COST"]["PER_GUEST"]
                    o.task = None
                    o.next_dec = day
            else:
                o.fatigue = clamp(o.fatigue - 3, 0, 100)
            if day < o.next_dec and o.task:
                continue
            # 판단
            cands = []
            pool = list(PERSONAL)
            if o.status in ("OFFICER", "GOVERNOR"):
                pool += ["dom_work", "soc_feast"]
                if o.order:
                    pool.append("ord_execute")
                if o.exit_stage >= 3:
                    pool.append("brk_resign")
                if o.exit_stage >= 4 and ctx_month.get("alt", 0) >= V["ALT_MIN"]:
                    pool.append("brk_defect")
            else:
                pool += ["life_wander", "life_labor"] + (["per_enlist"] if ENLIST_OPEN else [])
                if o.ideal == "HERMIT":
                    pool.append("life_seclude")
            best_k = max(nd, key=lambda k: nd[k])
            for act in pool:
                if o.cd.get(act, -1) > day:
                    continue
                if o.fatigue >= V["T_FATIGUE_BLOCK"] and act in ("grw_drill",):
                    continue
                ctx = dict(duty=nd[best_k], rel=0.0, alt=ctx_month.get("alt", 0), lord_score=0.4)
                if act in ("soc_visit", "soc_feast"):
                    others = [x for x in allo if x is not o and x.left_faction is None]
                    if not others:
                        continue
                    t = max(others, key=lambda x: rel[(o.id, x.id)])
                    ctx["rel"] = 0.5 * rel[(o.id, t.id)] / 100 + 0.3
                if act == "ord_execute":
                    ctx["duty"] = nd[o.order[0]]
                u_ = utility(o, act, ctx)
                if u_ is None:
                    continue
                if o.task and act == o.task[0]:
                    u_ += o.inertia() + (V["W_IN_ORDER"] * o.pp("fid") if act == "ord_execute" else 0)
                cands.append((act, u_))
            if o.task:
                keep = [u for a, u in cands if a == o.task[0]]
                best = max(cands, key=lambda x: x[1])
                if keep and best[1] <= keep[0] + V["SWITCH_COST"]["DEFAULT"]:
                    o.next_dec = day + V["PERIOD"]["L1"]["OFFICER"] if False else day + 10
                    continue
            act, _ = choose(o, cands)
            if act == "brk_resign":
                o.left_faction = ("resign", day)
                o.log["brk_resign"] = 1
                continue
            if act == "brk_defect":
                o.left_faction = ("defect", day)
                o.log["brk_defect"] = 1
                continue
            if act == "per_enlist":
                o.status = "OFFICER"
                o.rank = 0
                o.log["per_enlist"] = o.log.get("per_enlist", 0) + 1
                offs.append(o)
                frees.remove(o)
                continue
            k = None
            if act == "dom_work":
                k = best_k
            if act == "ord_execute":
                k = o.order[0]
            dl = ACTS[act][2]
            o.task = (act, k)
            o.left = max(1, dl)
            o.next_dec = day + 10
            if act in ("soc_visit",):
                o.cd[act] = day + 3
            if act == "soc_feast":
                o.cd[act] = day + V["CD"]["soc_feast"]
    return offs, frees, city


def mix(o):
    tot = sum(o.log.values()) or 1
    out = {}
    for a, n in o.log.items():
        out[CATEGORY[a]] = out.get(CATEGORY[a], 0) + n / tot
    return out


ENLIST_OPEN = True
CATS = ["직무", "수련", "교류", "휴식·대기", "유람", "생계", "은둔", "이탈"]


def main():
    archs = list(ARCH)
    out = ["# v_agent 결과 (12 문서 6.3)\n"]
    # A. 원형별 하루 배분 (소속 장수) — 원형마다 8명 × 시드 6
    out.append("## A. 원형별 하루 배분 · 소속 장수 (2년, 원형당 48명)\n")
    out.append("| 원형 | " + " | ".join(CATS[:5]) + " | 평균 충성 | 평균 성실도 | 임무 거부율 | 욕구 평균 (공·재·권·안·유·대) |")
    out.append("|" + "---|" * 10)
    for a in archs:
        acc = {c: 0 for c in CATS}
        loy = dil = n = ref = ordn = 0
        nds = [0] * 6
        for seed in range(6):
            offs, frees, _ = simulate(["청렴한 관리"] + [a] * 8, seed=seed + 1)
            for o in offs[1:]:
                m = mix(o)
                for c in CATS:
                    acc[c] += m.get(c, 0)
                loy += o.loyalty
                dil += o.d
                ref += o.refused
                ordn += o.orders
                for i, nn in enumerate(NEEDS):
                    nds[i] += o.need[nn]
                n += 1
        out.append(f"| {a} | " + " | ".join(f"{acc[c] / n:.0%}" for c in CATS[:5]) + f" | {loy / n:.0f} | {dil / n:.2f} | {ref / max(1, ordn):.0%} | "
                   + "·".join(f"{x / n:.0f}" for x in nds) + " |")
    # B. 재야
    global ENLIST_OPEN
    ENLIST_OPEN = False
    out.append("\n## B. 원형별 하루 배분 · 재야 (섬길 군주가 곁에 없는 상태, 원형당 24명)\n")
    out.append("| 원형 | 교류 | 수련 | 유람 | 생계 | 은둔 | 휴식·대기 | 2년 뒤 소지금 |")
    out.append("|---|---|---|---|---|---|---|---|")
    for a in archs:
        acc = {c: 0 for c in CATS}
        n = en = 0
        for seed in range(6):
            offs, frees, _ = simulate(["청렴한 관리"] + ["청렴한 관리"] * 3, seed=seed + 50, n_extra_free=0)
            fr = [Off(200 + i, a, random.Random(seed * 77 + i), status="FREE", rank=0) for i in range(4)]
        # 재야만 따로 돌린다
        for seed in range(6):
            o_list, frees, _ = simulate(["청렴한 관리"] + [a] * 4, seed=seed + 90, n_extra_free=4)
            allf = [o for o in o_list if o.id >= 100] + frees
            for o in allf:
                m = mix(o)
                tot = sum(v for k, v in m.items() if k != "직무") or 1
                for c in CATS:
                    acc[c] += m.get(c, 0) / tot if c != "직무" else 0
                en += o.gold
                n += 1
        out.append(f"| {a} | " + " | ".join(f"{acc[c] / n:.0%}" for c in ["교류", "수련", "유람", "생계", "은둔", "휴식·대기"]) + f" | {en / n:.0f} |")
    ENLIST_OPEN = True

    # C. 홀대 시나리오 (02 V6·V7·V8)
    def mistreat(m, offs, ctx):
        for o in offs[1:]:
            if m >= 2:
                o.pay_ratio = 0.3
                o.gap = 0.8
                o.aff_r = max(-40, o.aff_r - 3)
        ctx["alt"] = 0.3

    def kin_executed(m, offs, ctx):
        mistreat(m, offs, ctx)
        if m == 8:
            for o in offs[1:]:
                o.mem_ruler = -1.0
            ctx["shock"] = True

    def kin_only(m, offs, ctx):
        if m == 8:
            for o in offs[1:]:
                o.mem_ruler = -1.0
                o.aff_r = -40
            ctx["shock"] = True

    def reward_at(m, offs, ctx):
        mistreat(m, offs, ctx) if m < 10 else None
        if m >= 10:
            for o in offs[1:]:
                o.pay_ratio = 1.0
                o.gap = 0.0
                o.need["power"] = 80
                o.need["wealth"] = 80
            ctx["reward"] = 1.0

    out.append("\n## C. 홀대 시나리오 — 이탈 사다리 (2년, 원형당 8명 × 시드 4)\n")
    out.append("| 시나리오 · 원형 | 12개월 뒤 단계 분포 0/1/2/3/4/5 | 24개월 뒤 충성 | 하야 | 출분 | 배신 관문 B 열림 |")
    out.append("|---|---|---|---|---|---|")
    for title, sc, arch_l in [("홀대(체불 70%·승진 누락·대안 0.3)", mistreat, ["충직한 무인", "청렴한 관리", "야심가", "기회주의자"]),
                              ("홀대 + 8개월째 유대 장수 처형(원한 −1)", kin_executed, ["충직한 무인", "청렴한 관리"]),
                              ("대우는 정상, 8개월째 유대 장수 처형만", kin_only, ["충직한 무인", "청렴한 관리", "야심가"]),
                              ("홀대 10개월 뒤 포상·체불 해소", reward_at, ["청렴한 관리", "기회주의자"])]:
        for a in arch_l:
            dist = [0] * 6
            loy = n = rs = df = gate = 0
            for seed in range(4):
                offs, _, _ = simulate(["청렴한 관리"] + [a] * 8, seed=seed + 7, scenario=sc)
                for o in offs[1:]:
                    st = o.stage_hist[11] if len(o.stage_hist) > 11 else o.exit_stage
                    if title.startswith("홀대 10") and len(o.stage_hist) > 10:
                        st = o.stage_hist[10]
                    dist[st] += 1
                    loy += o.loyalty
                    rs += 1 if o.log.get("brk_resign") else 0
                    df += 1 if o.log.get("brk_defect") else 0
                    gate += 1 if (o.p["fid"] * 50 + 50 < V["GATE_FID_BETRAY"] or (-o.mem_ruler * 100) >= V["GATE_GRUDGE"]) else 0
                    n += 1
            label = "11개월째(포상 직후)" if title.startswith("홀대 10") else ""
            out.append(f"| {title} · {a} {label} | " + "/".join(str(x) for x in dist) + f" | {loy / n:.0f} | {rs / n:.0%} | {df / n:.0%} | {gate / n:.0%} |")
    out += section_d(archs)
    open("out_agent.md", "w", encoding="utf-8").write("\n".join(out) + "\n")
    print("\n".join(out))


def section_d(archs, seeds=3, days=360):
    """02 V13 · 12 R4: 홀대·위험 임무에서 임무 거부가 나오는가 (02 10.1 v0.2 거부 항)"""
    def slight(m, offs, ctx):
        for o in offs[1:]:
            if m >= 2:
                o.pay_ratio, o.gap = 0.3, 0.8
        ctx["alt"] = 0.3

    def danger(m, offs, ctx):
        ctx["order_risk"] = 0.2

    def both(m, offs, ctx):
        slight(m, offs, ctx)
        danger(m, offs, ctx)

    conds = [("정상 대우 · 내정 임무", None), ("홀대 · 내정 임무", slight), ("정상 대우 · 위험 임무(Risk 0.2)", danger), ("홀대 · 위험 임무", both),
             ("(참고) 정상 대우 · 위험 임무 · 02 현행 g 안위 −−", "02")]
    out = ["\n## D. 임무 거부율 (02 10.1 거부 항 · 02 V13, 1년, 원형당 8명 × 시드 3)\n",
           "홀대 = 체불 70%·승진 누락(gap_rank 0.8)·대안 0.3, 위험 임무 = 임무 Risk 0.2(출진·산적 토벌 — 전사·포로·중상 가능성). 값 = 거부 / 하달\n",
           "| 원형 | " + " | ".join(c for c, _ in conds) + " | 자존 p̂ | 의리 p̂ |", "|" + "---|" * (len(conds) + 3)]
    for a in archs:
        row = []
        global MIL_SYMS
        for _, sc in conds:
            ref = n = 0
            keep = MIL_SYMS
            if sc == "02":
                MIL_SYMS, sc = MIL_SYMS_02, danger
            for seed in range(seeds):
                offs, _, _ = simulate(["청렴한 관리"] + [a] * 8, days=days, seed=seed + 31, scenario=sc)
                for o in offs[1:]:
                    ref += o.refused
                    n += o.orders
            MIL_SYMS = keep
            row.append(f"{ref / max(1, n):.0%}")
        p = ARCH[a][0]
        out.append(f"| {a} | " + " | ".join(row) + f" | {p['prd']:+.1f} | {p['fid']:+.1f} |")
    return out


if __name__ == "__main__":
    main()
