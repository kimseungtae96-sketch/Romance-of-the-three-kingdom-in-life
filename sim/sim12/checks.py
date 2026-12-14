# 다른 문서가 정한 구조 제약을 12 값이 지키는지 검사 — 12 문서 6.0 표의 출처
# gen_doc.py 가 불러 표로 넣는다. 단독 실행: python -X utf8 -I checks.py
import sys
sys.path.insert(0, ".")
from params12 import ROWS, MATS

V = {r["key"]: r["value"] for r in ROWS}
MX = {m["key"]: m["rows"] for m in MATS}
NOTO07 = {"XS": 2, "S": 5, "M": 15, "L": 40, "XL": 100}   # 07 v0.2 6.1 명성·악명 등급값(07 소유) — 02 13.7 연합 이탈 제약 검사용


def noto_cost(d):
    return min(1.0, d / V["NOTO_COST_REF"])


MEM07 = {"S": 10, "M": 25, "L": 50, "XL": 80}             # 07 v0.2 5.5 기억 무게(07 소유) — WARY_NORM 검사용


L16_BASE = {"HIGHWAY": "PLAIN", "ROAD": "PLAIN", "TRAIL": "MOUNTAIN", "PLANK": "MOUNTAIN"}   # 03 v0.4.1 3.5 base_terrain


def l16_cap(road, terr):
    """03 v0.4.1 L16 cap(e) = ROAD[road].MAX × MV_TERRAIN_MULT[terr][FOOT] / MV_TERRAIN_MULT[base_terrain(road)][FOOT]"""
    t = MX["MV_TERRAIN_MULT"]
    return V["MAP_NEIGHBOR_LI_ROAD"][road]["MAX"] * t[terr]["FOOT"] / t[L16_BASE[road]]["FOOT"]


def l16_cap_ok():
    """모든 길 × 육상 지형에서 L16 상한이 보병 1만 15일 거리(가을 보통) 안이고, 지도 전체 상한 이하"""
    from v_travel import speed
    for road in L16_BASE:
        for terr in MX["MV_TERRAIN_MULT"]:
            cap = l16_cap(road, terr)
            if cap > V["MAP_NEIGHBOR_LI"]["MAX"] or cap > 15 * speed("UNIT_INFANTRY", road, terr, troops=10000) + 1e-9:
                return False
    return True


def r22_ok(sel):
    from v_battle import r22_intent
    res = r22_intent()[sel]
    return all(x[1] for x in (res if isinstance(res, list) else [res]))


def li_road_ok():
    t = V["MAP_NEIGHBOR_LI_ROAD"]
    mx = [t[r]["MAX"] for r in ("HIGHWAY", "ROAD", "TRAIL", "PLANK")]
    return chain(mx) and mx[-1] > 0 and all(0 < t[r]["MIN"] < t[r]["MAX"] for r in t) and mx[0] <= V["MAP_NEIGHBOR_LI"]["MAX"]


def num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def chain(vals):
    return all(a >= b for a, b in zip(vals, vals[1:]))


def road_ok():
    for prof in ("FOOT", "MOUNTED", "HEAVY", "COURIER"):
        seq = [MX["MV_ROAD_MULT"][r][prof] for r in ("HIGHWAY", "ROAD", "TRAIL", "PLANK")]
        seq = [x for x in seq if num(x)]
        if not chain(seq) or min(seq) <= 0:
            return False
    return True


def all_mult_positive():
    for r in ROWS:
        if r["key"].startswith("MV_") and r["key"].endswith("_MULT"):
            v = r["value"]
            vals = v.values() if isinstance(v, dict) else [v]
            if any(num(x) and x <= 0 for x in vals):
                return False
    for k in ("MV_ROAD_MULT", "MV_TERRAIN_MULT", "MV_SEASON_MULT", "MV_SEASON_TERRAIN"):
        for row in MX[k].values():
            if any(num(x) and x <= 0 for x in row.values()):
                return False
    return True


S = V["MV_BASE_SPEED"]
units = [v for k, v in S.items() if k.startswith("UNIT_")]
def bond_ok():
    m = MX["유대 종류별 가중 BOND_W_*"]["BOND_W_LOY"]
    x = lambda k: m[k] if num(m[k]) else 0
    return (min(x("PARENT_CHILD"), x("SWORN")) >= x("MENTOR") >= x("INLAW") >= x("KIN") > 0 and x("RIVAL") <= 0)


# ---------------------------------------------------------------------
# (v0.2.5) 다른 문서 값과의 일치 · JSON 키 규칙 (X07 · X08 · X11 · X20 · X22)
# ---------------------------------------------------------------------
import os, re
DOCDIR = os.path.join("..", "..", "설계서")


def _doc(prefix):
    for f in os.listdir(DOCDIR):
        if f.startswith(prefix) and f.endswith(".md"):
            return open(os.path.join(DOCDIR, f), encoding="utf-8").read()
    return ""


def _section(text, head, stop):
    i = text.find(head)
    if i < 0:
        return ""
    j = text.find(stop, i + len(head))
    return text[i: j if j > 0 else len(text)]


def _eq_inline(sec, rows):
    """`KEY`=값 꼴(07 10.5 · 08 12.7)에서 rows 의 값이 모두 같은가. 다른 것 목록을 돌려준다"""
    found = {k: float(v) for k, v in re.findall(r"`([A-Z][A-Z0-9_]*)`=\**(-?[0-9.]+)", sec)}
    return [r["key"] for r in rows if r["key"] not in found or abs(found[r["key"]] - float(r["value"])) > 1e-12]


def own07_mismatch():
    sec = _section(_doc("07_"), "### 10.5", "\n## ")
    return _eq_inline(sec, [r for r in ROWS if r["owner"] == "07"])


TUNED08 = set()   # 12 가 08 초기값에서 바꾼 키(없음). 바꾸면 여기에 넣고 비고에 적는다


def ev08_mismatch():
    sec = _section(_doc("08_"), "### 12.7", "\n---")
    return _eq_inline(sec, [r for r in ROWS if r["table"] == "wdp" and r["src"].startswith("08 12.7") and r["key"] not in TUNED08])


def cited11_mismatch():
    t = _doc("11_")
    found = {k: float(v) for k, v in re.findall(r"^\|\s*`([A-Z][A-Z0-9_]*)`\s*\|\s*\**(-?[0-9.]+)", t, re.M)}
    bad = []
    for r in ROWS:
        if r["owner"] != "11":
            continue
        vals = r["value"] if isinstance(r["value"], dict) else {r["key"]: r["value"]}
        bad += [k for k, v in vals.items() if k not in found or abs(found[k] - float(v)) > 1e-12]
    return bad


# 묶음 키의 칸을 다른 문서가 <묶음>_<칸> 으로 부르는 것 — JSON aliases 로 푼다(8장 묶음 이름표, X08)
ALIAS_GROUPS = {"W_L": "W_L_", "W_L_INST": "W_L_", "W_DP": "W_DP_", "W_INF": "W_INF_", "W_C": "W_C_", "W_D": "W_D_",
                "W_DET": "W_DET_", "W_CAP": "W_CAP_", "W_DOOM": "W_DOOM_", "W_T": "W_T_", "W_F": "W_F_", "W_LS": "W_LS_",
                "CD": "CD_"}
ALIAS_ROWKEY_MATS = ("BOND_W", "CITY_SIZE")   # 행 이름이 다른 문서의 키인 행렬
CITE_CELLS = ("M_LAX",)   # (v0.2.5) owner 11 묶음 중 칸이 11 의 키인 것 — JSON cited 에서 칸별 키로 편다(11 은 M_LAX_MIN · M_SLOTH 를 따로 둠)


def cited_entries():
    """params12.json cited — owner 11 행. CITE_CELLS 묶음은 칸을 키로 편다"""
    out = {}
    for r in ROWS:
        if r["owner"] != "11":
            continue
        if r["key"] in CITE_CELLS:
            for c, x in r["value"].items():
                out[c] = {"owner": "11", "value": x, "doc_key": r["key"]}
        else:
            out[r["key"]] = {"owner": "11", "value": r["value"]}
    return out


P11 = os.path.join("..", "sim11", "params11.json")


def params11_problems():
    """(v0.2.5, X07 · 11 v1.2.2 12.1) params11.json 과 대조: 형식, 키 겹침 없음, cited 값 같음"""
    import json
    if not os.path.exists(P11):
        return ["params11.json 없음"]
    d = json.load(open(P11, encoding="utf-8"))
    probs = [] if d.get("format") == "params11" else ["format"]
    k11 = set(d.get("values", {})) | set(d.get("matrices", {}))
    _, al, _ = json_index()
    own12 = {r["key"] for r in ROWS if r["owner"] != "11"} | {m["jkey"] for m in MATS}   # cited 는 11 키와 같은 이름이 정상
    probs += [f"겹침 {k}" for k in sorted(k11 & (own12 | set(al)))]
    for k, c in cited_entries().items():
        if d.get("values", {}).get(k) != c["value"]:
            probs.append(f"cited {k}")
    return probs


def json_index():
    """params12.json 의 키(values · matrices · cited)와 별칭을 만든다. (키 목록, 별칭 사전, 문제 목록)"""
    ident = re.compile(r"^[A-Za-z][A-Za-z0-9_]*$")
    keys = [r["key"] for r in ROWS] + [m["jkey"] for m in MATS]
    probs = [k for k in keys if not ident.match(k)]
    probs += sorted({k for k in keys if keys.count(k) > 1})
    alias = {}
    for g, pre in ALIAS_GROUPS.items():
        for c in V[g]:
            alias.setdefault(pre + c, []).append(f"{g}.{c}")
    for m in MATS:
        if m["jkey"] in ALIAS_ROWKEY_MATS:
            for rk in m["rows"]:
                if ident.match(rk) and rk.upper() == rk:
                    alias.setdefault(rk, []).append(f"{m['jkey']}.{rk}")
    probs += [a for a, t in alias.items() if len(t) > 1 or a in keys]
    return keys, {a: t[0] for a, t in sorted(alias.items())}, probs


ALIAS_SCAN_DOCS = ("02_", "04_")   # 묶음 칸을 <묶음>_<칸> 으로 부르는 문서


def alias_scan():
    """(v0.2.5, 04 N31) 집계 기준: 문서 전체(식 · 표 · 대응표 칸 포함)에 나오는 서로 다른 <묶음>_<칸> 꼴 이름.
    문서마다 (서로 다른 이름 수, 키로 풀림, 별칭으로 풀림, 안 풀림 목록)"""
    keys, al, _ = json_index()
    pre = "|".join(sorted(ALIAS_GROUPS, key=len, reverse=True))
    out = {}
    for d in ALIAS_SCAN_DOCS:
        toks = set(re.findall(r"\b((?:" + pre + r")_[A-Za-z][A-Za-z0-9_]*)\b", _doc(d)))
        out[d] = (len(toks), sum(t in keys for t in toks), sum(t in al and t not in keys for t in toks),
                  sorted(t for t in toks if t not in keys and t not in al))
    return out


CHECKS = [
    ("03 14.2", "육로 프로파일마다 HIGHWAY ≥ ROAD ≥ TRAIL ≥ PLANK > 0", road_ok()),
    ("03 14.2", "속도 COURIER_URGENT ≥ COURIER ≥ SOLO ≥ 모든 UNIT_*",
     S["COURIER_URGENT"] >= S["COURIER"] >= S["SOLO"] >= max(units)),
    ("03 14.2", "속도 UNIT_CAVALRY ≥ UNIT_INFANTRY ≥ UNIT_SIEGE", S["UNIT_CAVALRY"] >= S["UNIT_INFANTRY"] >= S["UNIT_SIEGE"]),
    ("03 14.2", "RUMOR 속도 ≤ REPORT 속도", S["RUMOR"] <= S["REPORT"]),
    ("03 14.2", "MV_FLOW_DOWN ≥ 1 ≥ MV_FLOW_UP > 0", V["MV_FLOW_DOWN"] >= 1 >= V["MV_FLOW_UP"] > 0),
    ("03 14.2", "모드 HASTE > NORMAL > STEALTH, FORCED > NORMAL > CAUTIOUS",
     V["MV_MODE_MULT"]["HASTE"] > V["MV_MODE_MULT"]["NORMAL"] > V["MV_MODE_MULT"]["STEALTH"]
     and V["MV_MODE_MULT"]["FORCED"] > V["MV_MODE_MULT"]["NORMAL"] > V["MV_MODE_MULT"]["CAUTIOUS"]),
    ("03 14.2", "피로 HASTE > NORMAL, FORCED > NORMAL",
     V["MV_FATIGUE_GAIN"]["HASTE"] > V["MV_FATIGUE_GAIN"]["NORMAL"] and V["MV_FATIGUE_GAIN"]["FORCED"] > V["MV_FATIGUE_GAIN"]["NORMAL"]),
    ("03 14.2", "부대 시야 ≥ 부대 접촉 거리", V["MV_SIGHT_LI"]["UNIT"] >= V["MV_CONTACT_LI"]["UNIT-UNIT"]),
    ("03 14.2", "정보 잡음 O1 ≥ O2 ≥ O3 ≥ 0, O4 = 0",
     chain([V["MV_INFO_NOISE"][k] for k in ("O1", "O2", "O3")]) and V["MV_INFO_NOISE"]["O3"] >= 0 and V["MV_INFO_NOISE"]["O4"] == 0),
    ("03 14.2", "MV_SEASON_STRANDED_MULT > 0", V["MV_SEASON_STRANDED_MULT"] > 0),
    ("03 14.2", "모든 MV_*_MULT > 0", all_mult_positive()),
    ("04 3.2", "EC_TAX_MULT LOW < 1 < HIGH", V["EC_TAX_MULT"]["LOW"] < 1 < V["EC_TAX_MULT"]["HIGH"]),
    ("04 4.2", "DOM_TROOP_FLOOR < EC_TROOP_CAP (규모마다)",
     all(V["DOM_TROOP_FLOOR"][s] < MX["도시 규모별 상한·초기값"]["EC_TROOP_CAP"][s] for s in ("SMALL", "MEDIUM", "LARGE"))),
    ("04 3.4", "급여가 관직 등급마다 오름", chain([V["PER_SALARY"][str(i)] for i in range(8, -1, -1)])),
    ("04 5.1", "승진 공적 요구가 등급마다 오름",
     chain([r["PER_MERIT_REQ"] for r in reversed(list(MX["관직 등급표"].values()))])),
    ("02 3.2", "TAU_MIN > 0, PERS_MIN > 0", V["TAU_MIN"] > 0 and V["PERS_MIN"] > 0),
    ("02 3.2", "RA_MIN ≤ RA_BASE ≤ RA_MAX", V["RA_MIN"] <= V["RA_BASE"] <= V["RA_MAX"]),
    ("02 10.3", "DP_T 단계가 오름차순", chain([V["DP_T"][str(i)] for i in range(5, 0, -1)])),
    ("02 10.4", "GATE_FID_BETRAY ≤ GATE_FID_ABSCOND", V["GATE_FID_BETRAY"] <= V["GATE_FID_ABSCOND"]),
    ("07 v0.3.2 5.4 · 10.5 (v0.2.5, X23)", "무게(INSULT 대) 50 < GATE_GRUDGE ≤ 무게(INSULT 특대) 80 — 오랜 섭정 해임 한 번으로 관문이 열림(07 3.4)", 50 < V["GATE_GRUDGE"] <= 80),
    ("07 10.5", "T_GRUDGE_GOAL ≤ 50", V["T_GRUDGE_GOAL"] <= 50),
    ("02 10.1", "T_D_LAX < T_D_FULL", V["T_D_LAX"] < V["T_D_FULL"]),
    ("08 12.7", "W_HIST · HIST_NUDGE < W_NEED · 2 · G_UNIT",
     V["W_HIST"] * V["HIST_NUDGE"] < V["W_NEED"] * 2 * V["G_UNIT"]),
    ("02 6.1", "W_EXIT 가 다른 모든 가중보다 큼(막힌 이탈은 고르지 않음)",
     V["W_EXIT"] > max(V[k] for k in ("W_NEED", "W_GOAL", "W_DUTY", "W_ORDER", "W_REL", "W_OPP", "W_POL", "W_COST", "W_RISK"))),
    ("02 6.4", "선택 폭 SELECT_BAND > 잡음 진폭 NOISE_AMP", V["SELECT_BAND"] > V["NOISE_AMP"]),
    ("09 · 10", "UI_AGE_RECENT_DAYS < UI_AGE_OLD_DAYS", V["UI_AGE_RECENT_DAYS"] < V["UI_AGE_OLD_DAYS"]),
    ("02 9.3", "T_CAMPAIGN_PWIN 이 EXPAND 에서 가장 낮고 DEFEND 에서 가장 높음",
     V["T_CAMPAIGN_PWIN"]["EXPAND"] == min(V["T_CAMPAIGN_PWIN"].values()) and V["T_CAMPAIGN_PWIN"]["DEFEND"] == max(V["T_CAMPAIGN_PWIN"].values())),
    ("02 9.4", "AI_TAX_BAND: HIGH_BELOW < NORMAL_FROM ≤ NORMAL_TO < LOW_ABOVE",
     V["AI_TAX_BAND"]["HIGH_BELOW"] < V["AI_TAX_BAND"]["NORMAL_FROM"] <= V["AI_TAX_BAND"]["NORMAL_TO"] < V["AI_TAX_BAND"]["LOW_ABOVE"]),
    # --- v0.2 추가 ---
    ("03 14.2 (v0.2)", "MV_INJURY_MULT: NONE ≥ LIGHT ≥ SERIOUS > 0 (✕ 칸 없음)",
     set(V["MV_INJURY_MULT"]) == {"NONE", "LIGHT", "SERIOUS"} and chain([V["MV_INJURY_MULT"][k] for k in ("NONE", "LIGHT", "SERIOUS")]) and V["MV_INJURY_MULT"]["SERIOUS"] > 0),
    ("03 14.2 (v0.3)", "MV_ATTACKER_RISK_MULT: SURGE ≥ UP > 1",
     V["MV_ATTACKER_RISK_MULT"]["SURGE"] >= V["MV_ATTACKER_RISK_MULT"]["UP"] > 1),
    ("09 5.6 · 03 4.7", "위험 등급 경계 0 < MID_FROM < HIGH_FROM < 1",
     0 < V["RISK_GRADE"]["MID_FROM"] < V["RISK_GRADE"]["HIGH_FROM"] < 1),
    ("03 7.1 · 12 자체", "MV_SIGHT_LI 거점 칸(GATE·FORT·PORT·FERRY) > 0, 관문·요새 ≥ 도시 ≥ 나루",
     all(V["MV_SIGHT_LI"].get(k, 0) > 0 for k in ("GATE", "FORT", "PORT", "FERRY"))
     and V["MV_SIGHT_LI"]["GATE"] >= V["MV_SIGHT_LI"]["CITY"] and V["MV_SIGHT_LI"]["FORT"] >= V["MV_SIGHT_LI"]["CITY"] >= V["MV_SIGHT_LI"]["FERRY"]),
    ("03 4.8", "0 < MV_STAY_DETECT ≤ 1", 0 < V["MV_STAY_DETECT"] <= 1),
    ("04 15.6 · 02 13.7 (v0.2.2: 04 v0.2.2 · 02 v0.4, 12 N7)", "DIP_ANNEX_POWER_RATIO > T_VASSAL_FREE_RATIO ≥ 1",
     V["DIP_ANNEX_POWER_RATIO"] > V["T_VASSAL_FREE_RATIO"] >= 1),
    ("04 15.6", "0 ≤ DIP_ANNEX_MIN_DAYS_EVENT ≤ DIP_ANNEX_MIN_DAYS",
     0 <= V["DIP_ANNEX_MIN_DAYS_EVENT"] <= V["DIP_ANNEX_MIN_DAYS"]),
    ("04 15.6", "DIP_COALITION_LEAVE_MULT ≥ 1", V["DIP_COALITION_LEAVE_MULT"] >= 1),
    ("04 6.9", "PER_ANNEX_RANK_CAP 가 관직 등급 0~8 안", 0 <= V["PER_ANNEX_RANK_CAP"] <= 8),
    ("02 13.7 (v0.2)", "HIGH_BELOW + W_TAX_GREED ≤ NORMAL_FROM (탐욕 태수도 정상 구간을 증세하지 않음)",
     V["AI_TAX_BAND"]["HIGH_BELOW"] + V["W_TAX_GREED"] <= V["AI_TAX_BAND"]["NORMAL_FROM"]),
    ("02 13.7 · 07 5.4", "T_GRUDGE ≤ GATE_GRUDGE", V["T_GRUDGE"] <= V["GATE_GRUDGE"]),
    ("02 13.7 (v0.2)", "W_HIST < min(W_NEED·G_UNIT, W_GOAL)", V["W_HIST"] < min(V["W_NEED"] * V["G_UNIT"], V["W_GOAL"])),
    ("02 13.7 (v0.2)", "0 < OPP_GRADE S < M < L ≤ 1", 0 < V["OPP_GRADE"]["S"] < V["OPP_GRADE"]["M"] < V["OPP_GRADE"]["L"] <= 1),
    ("02 13.7 (v0.2)", "0 < FOLLOW < 1 (안위·대의 목표 추종)", all(0 < x < 1 for x in V["FOLLOW"].values())),
    ("02 13.7 (v0.2)", "W_DP.SWORN_FOLLOW · ENTRUSTED ≤ W_DP.FID",
     max(V["W_DP"]["SWORN_FOLLOW"], V["W_DP"]["ENTRUSTED"]) <= V["W_DP"]["FID"]),
    ("02 13.7 (v0.2, 12 P3)", "T_CAMPAIGN_PWIN: EXPAND ≤ CONSOLIDATE ≤ DEFEND",
     V["T_CAMPAIGN_PWIN"]["EXPAND"] <= V["T_CAMPAIGN_PWIN"]["CONSOLIDATE"] <= V["T_CAMPAIGN_PWIN"]["DEFEND"]),
    ("12 자체", "MOVE_SAFE_GAP = RISK_GRADE.MID_FROM, T_ESCAPE_RISK = RISK_GRADE.HIGH_FROM (화면 등급과 AI 판단 일치)",
     V["MOVE_SAFE_GAP"] == V["RISK_GRADE"]["MID_FROM"] and V["T_ESCAPE_RISK"] == V["RISK_GRADE"]["HIGH_FROM"]),
    ("12 자체 (07 7.2 순서)", "BOND_W_LOY: 혈연·의형제 ≥ 스승 ≥ 인척 ≥ 일가 > 0, RIVAL ≤ 0",
     bond_ok()),
    ("02 13.7", "PERS_MIN > 0", V["PERS_MIN"] > 0),
    ("04 15.6 (v0.2.2, P13)", "0 < DIP_ANNEX_LORD_SHARE_MAX ≤ 1", 0 < V["DIP_ANNEX_LORD_SHARE_MAX"] <= 1),
    ("02 13.7 (v0.4, 12 N8)", "W_COAL.LOSS < W_NOTO · noto_cost(min(L, M × DIP_COALITION_LEAVE_MULT)), 의리 배율 1 (07 6.1 M 15 · L 40)",
     V["W_COAL"]["LOSS"] < V["W_NOTO"] * noto_cost(min(NOTO07["L"], NOTO07["M"] * V["DIP_COALITION_LEAVE_MULT"]))),
    ("02 13.7 (v0.4)", "0 < NOTO_COST_REF, W_NOTO_FID ≥ 0", V["NOTO_COST_REF"] > 0 and V["W_NOTO_FID"] >= 0),
    ("12 자체 (v0.2.2)", "W_DK_NOTO = W_NOTO (같은 악명은 어디서나 같은 효용)", V["W_DK_NOTO"] == V["W_NOTO"]),
    ("12 자체 (v0.2.2, 04 6.10 L 상한)", "NOTO_COST_REF ≥ L 이고 M × DIP_COALITION_LEAVE_MULT < L (배율이 상한에 잘리지 않고, 동맹 파기 < 연합 이탈 < 맹주 이탈 순서가 noto_cost 에 남음)",
     V["NOTO_COST_REF"] >= NOTO07["L"] and NOTO07["M"] * V["DIP_COALITION_LEAVE_MULT"] < NOTO07["L"]),
    ("03 14.2 · 3.5 L16 (v0.2.3, R-03-19 · v0.2.4 P16)", "MAP_NEIGHBOR_LI_ROAD: HIGHWAY.MAX ≥ ROAD.MAX ≥ TRAIL.MAX ≥ PLANK.MAX > 0, 길마다 0 < MIN < MAX, HIGHWAY.MAX ≤ MAP_NEIGHBOR_LI.MAX. (v0.2.4) 03 v0.4.1 L16 상한 cap = [길].MAX × MV_TERRAIN_MULT[지형][FOOT] ÷ MV_TERRAIN_MULT[기준 지형][FOOT](대로·일반 길 PLAIN, 산길·잔도 MOUNTAIN)이 모든 길 × 육상 지형 28칸에서 보병 1만 15일 거리(가을 보통) 이하이고 MAP_NEIGHBOR_LI.MAX 이하",
     li_road_ok() and l16_cap_ok()),
    ("07 v0.3 5.5 (v0.2.3, 07 합의)", "2 × 무게(M) < WARY_NORM ≤ 무게(XL) — 정황 두 건으로는 최대 경계가 안 되고, 물증 한 통이면 최대 경계",
     2 * MEM07["M"] < V["WARY_NORM"] <= MEM07["XL"]),
    ("12 자체 (v0.2.3)", "WARY_NORM ≤ MEM_NORM (경계도가 기억 합 상한 전에 포화)", V["WARY_NORM"] <= V["MEM_NORM"]),
    ("02 13.7 (v0.4.1, 11 D15 · R-02-30)", "0 < REACT_SWAY_CAP < SELECT_BAND (설득 묶음만으로 반응이 확정 수락 · 확정 거절로 굳지 않음)",
     0 < V["REACT_SWAY_CAP"] < V["SELECT_BAND"]),
    ("02 13.7 · A22 (v0.4.1, R-02-30)", "R22: 원한 0 · 방침 없음 · 인재 부족도 0 에서 공격 친화 이론 최대(Pers 2.30)여도 U_capture > U_kill (6.3 E 의도 검사)",
     r22_ok(0)),
    ("12 자체 (v0.2.4)", "R22 6.3 E 설계 의도: 원한 합 T_GRUDGE · 평범 → 베기, '베어라' 방침 · 평범 → 베기, 의형제 → 놓아주기, 은혜 갚기 → 놓아주기",
     r22_ok(slice(1, None))),
    # --- v0.2.5 ---
    ("07 v0.3.2 10.5 · 12.4 (나) (v0.2.5, X11 · R-07-9)", "07 소유 초기값 11개(owner 07)가 07 10.5 본문 값과 같다 — 07 이 바꾸면 여기서 멈춘다",
     not own07_mismatch()),
    ("11 v1.2.1 1.4 · N18 (v0.2.5, X22 · X07)", "11 확정값 인용(owner 11: FAME_NORM · STAT_NORM · M_LAX_MIN · M_SLOTH · MV_STAY_DETECT)이 11 본문 키 표 값과 같다",
     not cited11_mismatch()),
    ("07 10.5 (v0.2.5)", "COMPANION_KNOWN_MULT ≥ 1", V["COMPANION_KNOWN_MULT"] >= 1),
    ("08 12.7 (v0.2.5, X07)", "08 초기값 승인 23개가 08 12.7 본문 값과 같고(12 가 바꾼 키 없음), 제약 EV_SCENE_PER_DAY · EV_CHOICE_WAIT ≥ 1, EV_SCALE_* > 0",
     not ev08_mismatch() and V["EV_SCENE_PER_DAY"] >= 1 and V["EV_CHOICE_WAIT"] >= 1 and min(V["EV_SCALE_LIFE"], V["EV_SCALE_WORLD"], V["EV_SCALE_ROAD"]) > 0),
    ("10 11장 · 12 자체 (v0.2.5, X20)", "BIG_SPEND 는 CITY_STOCK_RATIO · PERSONAL_GOLD_RATIO 두 칸이고 둘 다 0 < 값 ≤ 1",
     set(V["BIG_SPEND"]) == {"CITY_STOCK_RATIO", "PERSONAL_GOLD_RATIO"} and all(0 < x <= 1 for x in V["BIG_SPEND"].values())),
    ("12 8장 (v0.2.5, X07 · X08)", "JSON 키(values · matrices · cited)가 모두 식별자이고 겹치지 않으며, 별칭(<묶음>_<칸> · 행 이름 키)이 키나 다른 별칭과 겹치지 않는다",
     not json_index()[2]),
    ("11 v1.2.3 12.1 · 12 8장 (v0.2.5, X07 · N20)", "params11.json(11 생성)이 format params11 이고, 12 의 values · matrices · aliases 와 키가 하나도 겹치지 않으며, 12 cited 5칸이 params11 values 와 같다",
     not params11_problems()),
    ("02 · 04 본문 · 12 8.2 (v0.2.5, X08 · 04 N31)", "02 · 04 문서 전체에 나오는 <묶음>_<칸> 꼴 이름이 모두 params12.json 키나 별칭으로 풀린다(8.2 끝 집계 표)",
     all(not v[3] for v in alias_scan().values())),
]


def table():
    out = ["| # | 출처 | 제약 | 결과 |", "|---|---|---|---|"]
    for i, (src, desc, ok) in enumerate(CHECKS, 1):
        out.append(f"| K{i} | {src} | {desc} | {'통과' if ok else '**위반**'} |")
    return "\n".join(out)


if __name__ == "__main__":
    print(table())
    bad = [c for c in CHECKS if not c[2]]
    print(f"\n위반 {len(bad)}건")
