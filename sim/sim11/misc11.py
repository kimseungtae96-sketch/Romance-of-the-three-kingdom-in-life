# 11 v1.1 신설 판정 공식 (03·04·06 요청분) — 문서 의사 코드와 1:1
import math
from field import clamp

STAT_NORM, FAME_NORM = 100, 1000

# ---- 검문 발각 (03 4.8) ----
CHK_P0 = {"CITY": 0.25, "GATE": 0.35, "FORT": 0.30, "PORT": 0.20, "FERRY": 0.20, "VILLAGE": 0.08, "HAMLET": 0.08}
CHK_W_FAME, CHK_W_KNOWN, CHK_KNOWN_CAP, CHK_W_WIT = 0.40, 0.12, 3, 0.30
CHK_STEALTH, CHK_WANTED, CHK_CI = 0.10, 0.15, 0.05
CHK_P_MIN, CHK_P_MAX = 0.03, 0.95
SCH_W_BRIBE, SCH_BRIBE_REF, SCH_BRIBE_FAIL = 0.10, 50, 0.10
MV_STAY_DETECT = 0.15

def bribe_resist(hook_resist=0.0, incorrupt=False, venal=False):
    return clamp(0.10 + hook_resist + (0.30 if incorrupt else 0) - (0.10 if venal else 0), 0, 0.90)

def p_gate(node, fame, known, def_wit, my_wit, stealth=False, hook_stealth=0.0, wanted=False, ci=0,
           bribe=0, resist=0.10, bribe_refused=False, waylay=0):
    # v1.2.2 (03 R-03-21): 길목 검색 가산은 clamp 안. waylay = 이 장수를 적대로 보는 세력의 길목 검색 장수 수(진입 때 수)
    b = 0.0
    if bribe > 0:
        b = SCH_BRIBE_FAIL if bribe_refused else -SCH_W_BRIBE * math.log(1 + bribe / SCH_BRIBE_REF) * (1 - resist)
    p = (CHK_P0[node] + CHK_W_FAME * fame / FAME_NORM + CHK_W_KNOWN * min(known, CHK_KNOWN_CAP)
         + CHK_W_WIT * (def_wit - my_wit) / STAT_NORM - (CHK_STEALTH if stealth else 0) - min(0.30, hook_stealth)
         + (CHK_WANTED if wanted else 0) + CHK_CI * ci + b + CHK_WAYLAY * min(CHK_WAYLAY_CAP, waylay))
    return clamp(p, CHK_P_MIN, CHK_P_MAX)

CHK_WAYLAY, CHK_WAYLAY_CAP = 0.08, 2     # 11 11.8 → v1.2.2 10.1 (03 v0.4.1 4.8)


def p_stay_cum(p, days):
    d = p * MV_STAY_DETECT
    return 1 - (1 - d) ** days

# ---- 탐문 (03 5.7 mov_search) ----
SRCH_P0 = {"VILLAGE": 0.45, "HAMLET": 0.45, "SITE": 0.35, "CITY": 0.25}
SRCH_W_CHA, SRCH_W_WIT, SRCH_W_FAME_S, SRCH_W_FAME_T, SRCH_W_HIDE, SRCH_HIDE_FULL, SRCH_UNTARGETED = 0.30, 0.15, 0.20, 0.30, 0.25, 720, 0.15
def p_search(node, cha, wit, fame_s, fame_t, hidden_days, targeted=True, hook=0.0):
    p = (SRCH_P0[node] + SRCH_W_CHA * (cha - 50) / STAT_NORM + SRCH_W_WIT * (wit - 50) / STAT_NORM
         + SRCH_W_FAME_S * fame_s / FAME_NORM + SRCH_W_FAME_T * fame_t / FAME_NORM
         - SRCH_W_HIDE * min(1, hidden_days / SRCH_HIDE_FULL) - (0 if targeted else SRCH_UNTARGETED) + hook)
    return clamp(p, 0.03, 0.90)

# ---- 산적 (03 5.6) ----
BANDIT_GRADE = {"LOW": (30, 20), "MID": (80, 30), "HIGH": (200, 40), "ATTACKER_UP": (300, 60), "ATTACKER_SURGE": (500, 70)}  # (인원, 훈련)
def bandit_grade(risk_day):
    return "LOW" if risk_day < 0.005 else ("MID" if risk_day < 0.015 else "HIGH")
def mob_valor(training, troops):
    return clamp(25 + 0.3 * training + 8 * math.log10(max(100, troops) / 100), 20, 80)
def solo_valor_bonus(escort=0, companions=0):
    return min(10, 2 * escort) + min(6, 3 * companions)
def exposure(stealth=False, group=1, escort=0, gold=0, gold_ref=300):
    return (0.6 if stealth else 1.0) / (1 + 0.3 * (group - 1)) / (1 + 0.15 * escort) * (1 + 0.5 * min(1, gold / gold_ref))
def p_first_sight(wit, stealth=False, sight_mul=1.0):
    return clamp(0.30 + 0.005 * (wit - 50) + (0.15 if stealth else 0) + 0.5 * (sight_mul - 1), 0.05, 0.90)

# ---- FieldScheme (04 v0.2.1 7.2.1 scheme_check FIELD·SIEGE·SIEGE_DEF, 키 이름 그대로) ----
SCH_P_MIN_F, SCH_P_MAX_F = 0.05, 0.90
SCH_P0 = {"FIRE": 0.35, "DISRUPT": 0.40, "FEINT_RETREAT": 0.45, "RALLY": 0.50, "FLOOD": 0.15, "AMBUSH": 0.75}
SCH_W_WIT_F = {"FIRE": 1.2, "DISRUPT": 1.2, "FEINT_RETREAT": 1.2, "RALLY": 1.0, "FLOOD": 1.2, "AMBUSH": 1.2}
SCH_RALLY_REF = 60
SCH_F_TERRAIN = {"FIRE": {"FOREST": 0.15, "HILL": 0.05, "PLAIN": 0.05}}
SCH_F_SEASON = {"FIRE": {"SPRING": 0, "SUMMER": -0.10, "AUTUMN": 0.10, "WINTER": 0.05},
                "FLOOD": {"SPRING": 0.05, "SUMMER": 0.15, "AUTUMN": 0, "WINTER": -0.20}}
SCH_F_TRAIN_REF = 50
SCH_F_TRAIN_OWN = {"FEINT_RETREAT": 0.004}
SCH_F_TRAIN_TGT = {"DISRUPT": 0.004}
SCH_F_EVENT = {"FIRE": 0.15, "FLOOD": 0.25}
SCH_F_VS_SIEGE_UNIT = 0.10
SCH_F_VS_NAVY = 0.10          # v1.2 (05 C19): 물 위 화공, 상대가 수군(묶인 선단)이면 가산
SCH_F_GRANARY = 0.10
SCH_F_WALL = {"FIRE": 0.20, "DISRUPT": 0.20, "FLOOD": 0.0}
SCH_F_ENGINE = {"TOWER": 0.15, "RAM": 0.15, "CATAPULT": 0.0}
SCH_F_MORALE, SCH_F_MORALE_REF = 0.005, 50
SCH_F_AMB_SIZE, SCH_F_AMB_SIZE_REF, SCH_F_AMB_DAYS = 0.05, 5000, 0.03
SCH_F_AMB_SCOUT, SCH_F_AMB_WARY, SCH_LURE_AMBUSH = 0.20, 0.10, 0.15
SCH_F_FLOOD_PREP, SCH_F_FLOOD_PREP_CAP = 0.015, 10      # 11 제안: FieldCtx.siege_days (04 7.2.1 에 없음)
SCH_REFLECT_P = 1.0
SCH_W_WIT = 1.2   # 전략 계략 공용 (7.2)

def ctx_mod_field(kind, ctx, fc):
    g = fc.get
    m = SCH_F_TERRAIN.get(kind, {}).get(g("terrain"), 0) + SCH_F_SEASON.get(kind, {}).get(g("season"), 0)
    m += SCH_F_TRAIN_OWN.get(kind, 0) * (g("own_training", 50) - SCH_F_TRAIN_REF)
    m -= SCH_F_TRAIN_TGT.get(kind, 0) * (g("target_training", 50) - SCH_F_TRAIN_REF)
    if kind in ("FIRE", "DISRUPT", "FEINT_RETREAT", "FLOOD"): m -= g("target_formation_resist", 0)
    m += SCH_F_EVENT.get(kind, 0) * (1 if g("event_boost") else 0)
    if kind == "FIRE" and g("target_is_siege_unit"): m += SCH_F_VS_SIEGE_UNIT
    if kind == "FIRE" and ctx == "FIELD" and g("target_is_navy"): m += SCH_F_VS_NAVY
    if kind == "FIRE" and ctx == "SIEGE" and g("granary"): m += SCH_F_GRANARY
    if ctx == "SIEGE": m += SCH_F_WALL.get(kind, 0) * (1 - g("wall_ratio", 1.0))
    if kind == "FIRE" and ctx == "SIEGE_DEF": m += max([SCH_F_ENGINE[e] for e in g("engines", [])] or [0])
    if kind == "RALLY": m += SCH_F_MORALE * min(0, g("current_morale", 50) - SCH_F_MORALE_REF)
    if kind == "AMBUSH":
        m -= SCH_F_AMB_SIZE * g("ambush_troops", 0) / SCH_F_AMB_SIZE_REF + SCH_F_AMB_DAYS * g("ambush_days", 0)
        m -= SCH_F_AMB_SCOUT * (1 if g("approach_scouted") else 0) + SCH_F_AMB_WARY * (1 if g("approach_wary") else 0)
        m += SCH_LURE_AMBUSH * (1 if g("lure_known") else 0)
    if kind == "FLOOD" and ctx == "SIEGE": m += SCH_F_FLOOD_PREP * min(SCH_F_FLOOD_PREP_CAP, g("siege_days", 0))
    return m

def p_scheme(kind, atk, dfn, ctx="FIELD", fc=None, hook_atk=0.0, hook_def=0.0):
    """04 7.2.1 P_s. RALLY 는 atk = 인망, dfn 무시(SCH_RALLY_REF). AMBUSH 의 hook = ambush.success / ambush.detect"""
    fc = fc or {}
    d = SCH_RALLY_REF if kind == "RALLY" else dfn
    return clamp(SCH_P0[kind] + SCH_W_WIT_F[kind] * (atk - d) / STAT_NORM + hook_atk - hook_def + ctx_mod_field(kind, ctx, fc),
                 SCH_P_MIN_F, SCH_P_MAX_F)

# ---- 외교 병합판 (04 6.9, 02 R12) ----
DIP_W_ANNEX_POST, DIP_W_ANNEX_SUCC, DIP_W_ANNEX_PRIDE = 0.30, 0.25, 0.50
POST_BONUS = {"VICEROY": 1, "GOVERNOR": 0, "RANK_ONLY": -1}
def post_fit(expect_rank, offered_rank, post):
    return clamp(1 - max(0, expect_rank - (offered_rank + POST_BONUS[post])) / 4, 0, 1)
def annex_terms(expect_rank, offered_rank, post, succ, ambition, pride):
    return (DIP_W_ANNEX_POST * post_fit(expect_rank, offered_rank, post) + (DIP_W_ANNEX_SUCC if succ else 0)
            - DIP_W_ANNEX_PRIDE * (0.6 * ambition + 0.4 * pride) / 100)
def p_choose(du, tau):
    return 1 / (1 + math.exp(-du / tau))
