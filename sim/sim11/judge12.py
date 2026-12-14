# 11 v1.2 11.4~11.9 공식 — 04 v0.2.1 판정식(5.4·5.9·5.10·5.12·5.14·6.4·6.5·6.7·7.2·7.3·7.5)에 11 값을 넣은 것
# 키 이름은 04 15장 그대로. 11 이 새로 제안하는 키는 # 11 제안 표시.
import math

STAT_NORM, FAME_NORM, RANK_NORM = 100, 1000, 4

# ---------- 2.8 설득 척도 (v1.1) ----------
DEBATE_GRADE = {"ROUT": 1.0, "WIN": 0.4, "DRAW": 0.0, "LOSS": -0.2, "ROUT_LOSS": -0.5}
PERSUADE_SUCCESS = {None: 0.0, "S": 0.15, "M": 0.30, "L": 0.60}

# ---------- 5.9 등용 (R02 제도 입력) ----------
PER_W = dict(CHARM=0.30, FAME=0.20, RANK=0.40, GIFT=0.15, VISIT=0.30, DEBATE=0.40, LEGIT=0.30, NOTOR=0.30,
             SECLUDE=0.40, DEBATE_COUNCIL=0.30, ESCAPE_FAIL=0.20)
PER_W_WATCH = 0.05            # 확률 단위 (05 cap_escape 에서 뺀다)
PER_VISIT_NORM, PER_SECLUDE_VISIT_MULT = 3, 1.5   # 12 값
PER_GIFT_STIPEND_MONTHS = 6   # v1.2.2 확정 (04 v0.2.4 5.9, X09 · N24). 대상 재물 기준 = max(개인 재물, 월 봉록 × 이 값)
# v1.2.2 (12 N16): 은둔 감점의 방문 완화 — 은둔 항 = −PER_W_SECLUDE · (1 − PER_SECLUDE_RELIEF · min(1, 방문/PER_VISIT_NORM))
# 기본 인자 relief=0.0 · seclude_mult=None 이면 v1.2.1 식 그대로(옛 결과 재현용). 채택값은 v_sway11.py 가 넘긴다.
# 채택(v1.2.2) = 02 v0.4.3 A24 · 6.4 구조: 은둔 대상의 방문은 은둔 감점 해소(완화 1.0, 내용)로만 세고 방문 설득 항은 0
SECLUDE_RELIEF_02, SECLUDE_VISIT_MULT_02 = 1.0, 0.0
REACT_SWAY_CAP = 0.35         # 12 v0.2.4 값 (02 소유 키) — 읽기만 한다
SWAY_R02 = ("인망", "방문", "설전")                  # 02 6.4 설득 묶음 (R02 · R03 · 포로판)
SWAY_R12 = ("사절 인망", "사절 명성", "설전", "전객")  # 02 6.4 설득 묶음 (R12). 국서 감점은 같은 칸이라 설득으로 셈 (12 v_sway 와 같음)


def r02_terms(charm=50, d=1.0, lord_fame=0, rank_gap=0, gift_ratio=0.0, visits=0, debate=None, persuade=None,
              legit=0.0, han=False, notor=0, secluded=False, relief=0.0, seclude_mult=None):
    mult = PER_SECLUDE_VISIT_MULT if seclude_mult is None else seclude_mult
    vis_w = PER_W["VISIT"] * (mult if secluded else 1)
    t = {
        "인망": PER_W["CHARM"] * charm / STAT_NORM * d,
        "명성": PER_W["FAME"] * lord_fame / FAME_NORM,
        "등급": PER_W["RANK"] * rank_gap / RANK_NORM,
        "예물": PER_W["GIFT"] * min(1.0, gift_ratio),
        "방문": vis_w * min(1.0, visits / PER_VISIT_NORM),
        "설전": PER_W["DEBATE"] * ((DEBATE_GRADE[debate] if debate else 0) + PERSUADE_SUCCESS[persuade]),
        "정통성": PER_W["LEGIT"] * legit * (1 if han else 0),
        "악명": -PER_W["NOTOR"] * notor / FAME_NORM,
        "은둔": -PER_W["SECLUDE"] * (1 - relief * min(1.0, visits / PER_VISIT_NORM)) if secluded else 0.0,
    }
    return t


# ---------- 6.5 외교 (R12 제도 입력) ----------
DIP_W = dict(VALUE=1.0, GOOD=0.40, THREAT=0.20, POWER=0.30, ENVOY=0.25, FAME=0.10, DEBATE=0.35, POST=0.08,
             LEGIT=0.15, BOND=0.15, NOTOR=0.30, BROKEN=0.20, DUTY=0.35)
DIP_LETTER_PENALTY = 0.2      # 12 값
DIP_THREAT_CAP = 2.0          # 11 제안: common_threat 상한
DIP_BROKEN_DAYS, DIP_BROKEN_CAP = 1080, 3   # 11 제안: "최근" = 3년, 최대 3건


def r12_terms(value=0.0, goodwill=0, threat=0.0, p_prop=1.0, p_recv=1.0, envoy_charm=None, d=1.0, envoy_fame=0,
              debate=None, persuade=None, envoy_chief=False, legit_p=0.0, legit_r=0.0, bonds=0, notor=0, broken=0, duty=False):
    letter = envoy_charm is None
    t = {
        "조항 가치": DIP_W["VALUE"] * value,
        "우호도": DIP_W["GOOD"] * goodwill / 100,
        "공동 위협": DIP_W["THREAT"] * min(DIP_THREAT_CAP, threat),
        "전력차": DIP_W["POWER"] * (p_prop - p_recv) / max(p_prop, p_recv),
        "사절 인망": (-DIP_LETTER_PENALTY if letter else DIP_W["ENVOY"] * envoy_charm / STAT_NORM * d),
        "사절 명성": 0.0 if letter else DIP_W["FAME"] * envoy_fame / FAME_NORM,
        "설전": 0.0 if letter else DIP_W["DEBATE"] * ((DEBATE_GRADE[debate] if debate else 0) + PERSUADE_SUCCESS[persuade]),
        "전객": DIP_W["POST"] if (envoy_chief and not letter) else 0.0,
        "정통성": DIP_W["LEGIT"] * (legit_p - legit_r),
        "혼인·질자": DIP_W["BOND"] * bonds,
        "악명": -DIP_W["NOTOR"] * notor / FAME_NORM,
        "파기 기록": -DIP_W["BROKEN"] * min(DIP_BROKEN_CAP, broken),
        "의무": DIP_W["DUTY"] if duty else 0.0,
    }
    return t


def sway_split(terms, keys):
    """02 6.4: (설득 묶음 합, 내용 묶음 합)"""
    sw = sum(v for k, v in terms.items() if k in keys)
    return sw, sum(terms.values()) - sw


def sway_eff(sway, cap=REACT_SWAY_CAP):
    """02 6.4 설득 상한. cap=None 이면 상한 없음(v1.2.1 사례)"""
    return sway if cap is None else cap * math.tanh(sway / cap)


def react_add(terms, keys, cap=REACT_SWAY_CAP):
    """02 6.4 반응 판단에 실제로 더해지는 제도 입력 = 내용 + sway_eff(설득)"""
    sw, ct = sway_split(terms, keys)
    return ct + sway_eff(sw, cap)


def p_react(delta, tau=0.24, band=0.5):
    """02 6.4 2지선다: SELECT_BAND 안이면 softmax(τ), 밖이면 확정"""
    if delta >= band: return 1.0
    if delta <= -band: return 0.0
    return 1 / (1 + math.exp(-delta / tau))


# ---------- 5.12 정통성 ----------
LEG_TITLE = {"CHIEF": 0.0, "PREFECT": 0.05, "INSPECTOR": 0.15, "GOVERNOR_GENERAL": 0.25, "DUKE": 0.35, "KING": 0.50, "EMPEROR": 0.70}
LEG_SOURCE = {"GRANTED": 1.0, "SELF": 0.7, "USURPED": 0.5}
LEG_EMPEROR, LEG_BLOOD, LEG_CAPITAL, LEG_CAPITAL_NORM, LEG_USURP, LEG_REBEL = 0.30, 0.15, 0.10, 2, 0.45, 0.25


def legit(title, source, emperor=False, blood=False, capitals=0, rebel=False):
    v = (LEG_TITLE[title] * LEG_SOURCE[source] + LEG_EMPEROR * emperor + LEG_BLOOD * blood
         + LEG_CAPITAL * min(1.0, capitals / LEG_CAPITAL_NORM) - LEG_USURP * (source == "USURPED") - LEG_REBEL * rebel)
    return max(-1.0, min(1.0, v))


# ---------- 7.2 · 7.3 전략 계략 ----------
SCH_W_WIT, SCH_W_PREP, SCH_W_LOCAL, SCH_W_CI = 1.0, 0.15, 0.10, 0.08
SCH_P_MIN, SCH_P_MAX = 0.05, 0.90
SCH_E_FAIL, SCH_E_CI, SCH_E_FAME, SCH_E_WIT, SCH_E_MIN, SCH_E_MAX = 0.20, 0.08, 0.20, 0.30, 0.03, 0.95
# kind: (P0, E0, PREP_MIN, PREP_MAX = PREP_FULL, MERIT, COST)
SCH = {
    "UNREST":     (0.55, 0.25, 1, 10, 20, 50),
    "RIOT":       (0.30, 0.35, 3, 15, 45, 300),
    "SOW_DOUBT":  (0.40, 0.30, 2, 10, 30, 60),
    "SLANDER":    (0.45, 0.30, 0, 0, 0, 0),
    "BRIBE":      (0.65, 0.20, 0, 5, 20, 0),
    "FALSE_NEWS": (0.55, 0.15, 1, 5, 15, 30),
    "LURE":       (0.45, 0.20, 1, 5, 20, 30),
    "AGENT":      (0.45, 0.25, 2, 10, 30, 200),
    "SIGNAL_JAM": (0.50, 0.20, 1, 7, 15, 50),
    "BURN_STORE": (0.35, 0.35, 1, 7, 40, 80),
    "BURN_PLANK": (0.50, 0.30, 0, 3, 30, 0),
    "JAILBREAK":  (0.40, 0.40, 1, 7, 40, 50),
    "STRIKE":     (0.45, 0.60, 0, 5, 30, 40),
    "FLUSH":      (0.30, 0.00, 0, 0, 15, 0),
}
NO_CHECK = {"WAYLAY", "COUNTER"}   # 판정 없음 (머무는 동안 효과 / 자기 도시)
SCH_F_SEASON_FIRE = {"봄": 0.0, "여름": -0.10, "가을": 0.10, "겨울": 0.05}   # v1.1 3.11 키 공용
SCH_F_GRANARY = 0.10
SCH_FLUSH_CI = 0.10       # 11 제안: 색출은 자기 도시 방첩이 + (04 FLUSH 식 명시 요청)


def p_scheme(kind, atk, dfn, prep=0, d=1.0, local=False, ci=0, ctx=0.0, hook=0.0):
    P0, E0, pmin, pmax, merit, cost = SCH[kind]
    prep_term = SCH_W_PREP * min(1.0, prep / pmax) * d if pmax > 0 else 0.0   # 준비가 없는 종류는 준비 항 0
    if kind == "FLUSH":
        p = P0 + SCH_W_WIT * (atk - dfn) / STAT_NORM + SCH_FLUSH_CI * ci + hook + ctx
    else:
        p = P0 + SCH_W_WIT * (atk - dfn) / STAT_NORM + hook + prep_term + SCH_W_LOCAL * local - SCH_W_CI * ci + ctx
    return max(SCH_P_MIN, min(SCH_P_MAX, p))


def p_expose(kind, success, ci=0, fame=0, wit=60):
    E0 = SCH[kind][1]
    p = E0 + SCH_E_FAIL * (0 if success else 1) + SCH_E_CI * ci + SCH_E_FAME * fame / FAME_NORM - SCH_E_WIT * wit / STAT_NORM
    return max(SCH_E_MIN, min(SCH_E_MAX, p))


# ---------- 7.5 서신 가로채기 ----------
SCH_ICPT_NODE, SCH_ICPT_SIEGE, SCH_ICPT_CI, SCH_ICPT_WAYLAY, SCH_ICPT_SIGHT = 0.03, 0.40, 0.5, 2.0, 0.5
SCH_READ_AND_PASS_P, SCH_ICPT_CONTACT = 0.30, 0.50


def p_icpt(nodes, besieged=False):
    """nodes: [(ci, waylay_count, sight_exposed)] — 발신 세력과 WAR 인 세력의 노드만"""
    ps = 1.0
    for ci, wl, sg in nodes:
        w = 1 + SCH_ICPT_CI * ci + SCH_ICPT_WAYLAY * wl + SCH_ICPT_SIGHT * sg
        ps *= 1 - min(1.0, SCH_ICPT_NODE * w)
    if besieged:
        ps *= 1 - SCH_ICPT_SIEGE
    return 1 - ps


# ---------- 4.3 착복 · 5.14 내응·반란 · 6.4 사절 은밀 ----------
SCH_P0_SKIM, SCH_W_SKIM_RATE, SCH_W_AUDIT, SCH_W_HIDE, SKIM_P_MIN, SKIM_P_MAX = 0.053, 0.30, 0.30, 0.10, 0.005, 0.60   # MIN·MAX 는 11 제안 키
SCH_P0_COLLUDE, SCH_W_ROLE, SCH_W_COLLUDE_WIT, SCH_W_COLLUDE_DEF = 0.40, 0.25, 0.30, 0.30
SCH_P0_REBEL, SCH_W_FOLLOW, SCH_W_GOV, SCH_W_ABSENT = 0.30, 0.50, 0.30, 0.20
SCH_P_ENVOY_EXPOSE, SCH_W_ENVOY_WIT = 0.30, 0.25


def clamp(x, a, b):
    return max(a, min(b, x))


def p_skim(rate, wit, auditor_admin=None):
    p = SCH_P0_SKIM + SCH_W_SKIM_RATE * rate - SCH_W_HIDE * wit / STAT_NORM
    if auditor_admin is not None:
        p += SCH_W_AUDIT * auditor_admin / STAT_NORM
    return clamp(p, SKIM_P_MIN, SKIM_P_MAX)


def p_collude(role, wit, def_wit, ci=0):
    return clamp(SCH_P0_COLLUDE + SCH_W_ROLE * role + SCH_W_COLLUDE_WIT * wit / STAT_NORM
                 - SCH_W_COLLUDE_DEF * def_wit / STAT_NORM - SCH_W_CI * ci, SCH_P_MIN, SCH_P_MAX)


def p_rebel(follow, gov_cmd, gov_cha, ci=0, absent=False):
    return clamp(SCH_P0_REBEL + SCH_W_FOLLOW * follow - SCH_W_GOV * (gov_cmd + gov_cha) / 2 / STAT_NORM
                 - SCH_W_CI * ci + SCH_W_ABSENT * absent, SCH_P_MIN, SCH_P_MAX)


def p_envoy_expose(wit, ci=0):
    return clamp(SCH_P_ENVOY_EXPOSE + SCH_W_CI * ci - SCH_W_ENVOY_WIT * wit / STAT_NORM, SCH_P_MIN, SCH_P_MAX)


# ---------- 2.6 · 5.4 공적 ----------
MERIT_BASE = {"DOM": 10, "TRANSPORT": 10, "RECRUIT": 10, "ENVOY": 10, "SCHEME": 1, "SCOUT": 3, "BATTLE": 10, "COUNCIL": 1, "ORDER": 1}
MERIT_ORDER_BONUS = 0.20
MERIT_TRANS_NORM, MERIT_RECRUIT_NORM, MERIT_DIP_NORM = 10000, 100, 0.05
MERIT_ENVOY_RETURN, MERIT_PROPOSAL_SHARE = 5, 0.20
MERIT_LOSS_NORM, MERIT_DEFEAT, MERIT_ORDER_FAIL, MERIT_RIOT, MERIT_CITY_LOST = 1000, 5, 0.5, 30, 100
MERIT_GRADE = (20, 50)     # S < 20 ≤ M < 50 ≤ L


def battle_size(days, killed, win=True, role="LEAD"):
    """11 제안: 05 10장 '참가 일수·격파 병력 비례' 의 size_norm (부장은 절반)"""
    s = 0.5 * days + 1.0 * killed / 1000 if win else 0.2 * days
    return s * (1 if role == "LEAD" else 0.5)


def merit(source, size, d=1.0, order=False):
    return MERIT_BASE[source] * size * d * (1 + MERIT_ORDER_BONUS if order else 1)
