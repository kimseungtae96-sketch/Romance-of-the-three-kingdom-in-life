# 12 문서(경제·시간·AI 효용 점수표)의 모든 값 — 단일 출처.
# 문서 표(gen_doc.py)와 시제품용 JSON(params12.json)과 검증 시뮬레이션이 모두 이 파일을 읽는다.
# 값을 바꿀 때는 이 파일만 고치고 gen_doc.py 를 다시 돌린다.
#
# 행 형식: R(table, key, value, unit, src, note)
#   table : 문서 안 표 id (gen_doc.py 의 <!--T:id--> 자리에 들어간다)
#   key   : 다른 문서가 쓴 파라미터 키 그대로. 종류별 표는 dict 값
#   unit  : 단위
#   src   : 키를 처음 쓴 문서·절
#   note  : 근거·제약 (짧게)
#   owner : (v0.2.5) 값 출처 문서. "12" = 12 가 정한 값(다른 문서가 이름·초기값을 냈고 12 가 승인한 키 포함),
#           "07" = 07 10.5 가 값 출처이고 12 는 JSON 으로 운반만(07 12.4 (나)), "11" = 11 확정값 인용(JSON values 에 넣지 않음, 8장)
# 행렬 표는 M(table, key, rows_dict, unit, src, note) — rows_dict = {행: {열: 값}}

ROWS = []
MATS = []

def R(table, key, value, unit="", src="", note="", owner="12"):
    ROWS.append(dict(table=table, key=key, value=value, unit=unit, src=src, note=note, owner=owner))

def M(table, key, rows, unit="", src="", note="", owner="12", jkey=None):
    MATS.append(dict(table=table, key=key, rows=rows, unit=unit, src=src, note=note, owner=owner, jkey=jkey or key))

SEASONS = ["SPRING", "SUMMER", "AUTUMN", "WINTER"]
REF_SLIGHT, REF_DANGER = 0.8, 0.8     # 02 10.1 임무 거부 항 — 6.3 D(v_agent) 로 맞춘 값

# =====================================================================
# 3. 시간
# =====================================================================
R("days", "DAYS_SHORT", 3, "일", "04 2.1", "D1. 대화·순찰·모집 같은 짧은 일")
R("days", "DAYS_MID", 10, "일", "04 2.1", "D2. 보통 내정 작업 한 번")
R("days", "DAYS_LONG", 20, "일", "04 2.1", "D3. 시설·길 닦기 한 번")
R("days", "DAYS_XLONG", 45, "일", "04 2.1", "D4. 성곽 증축 같은 큰 공사 한 번")

R("domdays", "DOM_DAYS", {"FARM": 10, "MARKET": 10, "PATROL": 5, "RELIEF": 5, "LEVY": 5, "DRILL": 10,
                          "CHEER": 3, "WALL": 10, "GATE": 5, "RAMPART": 45, "SUPPRESS": 10, "ENGINE": 10,
                          "ROAD_FIX": 10, "ROAD_UP": 20, "RELAY": 20, "GRAIN_TRADE": 2, "SURVEY": 5, "DEMOLISH": 0},
  "일", "04 2.1·4.2", "등급 기본값을 덮어쓰는 행동별 값. 순찰·모집·구휼은 월 2~3회 반복되도록 5일")
R("domdays", "DOM_BUILD_DAYS", {"MARKET": 20, "IRRIGATION": 20, "GRANARY": 20, "BARRACKS": 20, "DRILL_GROUND": 20,
                                "WORKSHOP": 20, "LIBRARY": 45, "INFIRMARY": 20, "WATCHTOWER": 20, "BEACON": 20, "GUESTHOUSE": 20},
  "일", "04 4.2", "한 번의 작업 길이. 완성은 EC_FAC_WORK 누적(보통 2~3번)")
R("domdays", "DOM_LOAD_DAYS", 2, "일", "04 4.4", "적재 1일 + 하역 1일")
R("domdays", "DOM_POLICY_LOCK_DAYS", 60, "일", "04 3.2", "방침을 두 달은 유지")
R("domdays", "PER_STIPEND_LOCK_DAYS", 180, "일", "04 5.5", "")
R("domdays", "PER_CAPITAL_LOCK_DAYS", 720, "일", "04 5.8", "")
R("domdays", "LIFE_DAYS", {"life_rumor": 3, "life_shop": 1,
                           "life_labor": 10, "life_seclude": 60, "life_teach": 20, "life_wander": 0,
                           "soc_visit": 1, "soc_feast": 1, "soc_secret": 1, "soc_quarrel": 1, "soc_sworn": 1,
                           "soc_marriage": 3, "soc_mentor": 1},
  "일", "02 8.2 (신규 키, 02 v0.2 수용)",
  "02 개인 행동의 소요. life_wander 는 이동 일수만. v0.2: 옛 칸 trn_drill·trn_learn·life_rest 를 뺐다 — "
  "grw_* 의 일수는 06 7장이 정한다(단련·병서·모략·경세 5일, 사사·독서 10일, 요양 5일, 치료 3일. 02 13.9)")

# --- 이동 ---
R("mvspeed", "MV_BASE_SPEED", {"SOLO": 60, "UNIT_INFANTRY": 30, "UNIT_ARCHER": 30, "UNIT_CAVALRY": 42,
                               "UNIT_NAVY": 40, "UNIT_SIEGE": 18, "TRANSPORT": 22, "COURIER": 120,
                               "COURIER_URGENT": 200, "REPORT": 120, "RUMOR": 50},
  "리/일", "03 4.2", "일반 길·평지·보통 모드 기준. 부대 30리 = 03이 적은 1사(舍) 관례. 수군은 수로 위 값")
M("mvroad", "MV_ROAD_MULT", {
    "HIGHWAY": {"FOOT": 1.25, "MOUNTED": 1.25, "HEAVY": 1.20, "COURIER": 1.25, "NAVAL": "✕"},
    "ROAD":    {"FOOT": 1.00, "MOUNTED": 1.00, "HEAVY": 1.00, "COURIER": 1.00, "NAVAL": "✕"},
    "TRAIL":   {"FOOT": 0.65, "MOUNTED": 0.45, "HEAVY": 0.30, "COURIER": 0.70, "NAVAL": "✕"},
    "PLANK":   {"FOOT": 0.45, "MOUNTED": 0.25, "HEAVY": "✕", "COURIER": 0.50, "NAVAL": "✕"},
    "WATER":   {"FOOT": 1.00, "MOUNTED": "✕", "HEAVY": 1.60, "COURIER": 1.00, "NAVAL": 1.00},
  }, "배", "03 4.2",
  "열 = 03 terrain_class 와 같은 계열(FOOT=개인·보병·궁병, MOUNTED=기병, HEAVY=공성·수송, COURIER=전령·보고·소문, NAVAL=수군). "
  "✕ = 통행 불가(03 2.3). WATER·FOOT 는 개인 승선, HEAVY 1.60 은 수운 허용 시 수송대(04 4.4)")
M("mvterrain", "MV_TERRAIN_MULT", {
    "PLAIN":    {"FOOT": 1.00, "MOUNTED": 1.00, "HEAVY": 1.00, "COURIER": 1.00},
    "HILL":     {"FOOT": 0.90, "MOUNTED": 0.85, "HEAVY": 0.80, "COURIER": 0.90},
    "MOUNTAIN": {"FOOT": 0.75, "MOUNTED": 0.60, "HEAVY": 0.60, "COURIER": 0.80},
    "FOREST":   {"FOOT": 0.80, "MOUNTED": 0.60, "HEAVY": 0.65, "COURIER": 0.85},
    "MARSH":    {"FOOT": 0.60, "MOUNTED": 0.50, "HEAVY": 0.45, "COURIER": 0.70},
    "RIVER":    {"FOOT": 0.90, "MOUNTED": 0.85, "HEAVY": 0.80, "COURIER": 0.90},
    "DESERT":   {"FOOT": 0.80, "MOUNTED": 0.85, "HEAVY": 0.70, "COURIER": 0.85},
  }, "배", "03 4.2", "NAVAL 은 수로 간선에만 있으므로 1.0 고정. 03 2.4 의 느림 표기 순서를 지킴")
M("mvseason", "MV_SEASON_MULT", {
    "HIGHWAY": {"SPRING": 1.00, "SUMMER": 1.00, "AUTUMN": 1.00, "WINTER": 0.90},
    "ROAD":    {"SPRING": 0.95, "SUMMER": 0.95, "AUTUMN": 1.00, "WINTER": 0.85},
    "TRAIL":   {"SPRING": 0.90, "SUMMER": 0.90, "AUTUMN": 1.00, "WINTER": 0.70},
    "PLANK":   {"SPRING": 0.90, "SUMMER": 0.85, "AUTUMN": 1.00, "WINTER": 0.70},
    "WATER":   {"SPRING": 1.00, "SUMMER": 1.05, "AUTUMN": 1.00, "WINTER": 0.80},
  }, "배", "03 2.7", "가을이 원정 철이 되도록 가을 1.0. 결빙·통행 불가는 지도 blocked_seasons")
M("mvseasonterr", "MV_SEASON_TERRAIN", {
    "MARSH":    {"SPRING": 0.90, "SUMMER": 0.80, "AUTUMN": 1.00, "WINTER": 1.00},
    "MOUNTAIN": {"SPRING": 1.00, "SUMMER": 1.00, "AUTUMN": 1.00, "WINTER": 0.80},
    "DESERT":   {"SPRING": 1.00, "SUMMER": 0.85, "AUTUMN": 1.00, "WINTER": 0.95},
    "RIVER":    {"SPRING": 1.00, "SUMMER": 0.90, "AUTUMN": 1.00, "WINTER": 1.00},
  }, "배", "03 2.7", "표에 없는 지형·계절은 1.0")
R("mvstate", "MV_SEASON_STRANDED_MULT", 0.5, "배", "03 2.7", "> 0")
R("mvstate", "MV_FLOW_DOWN", 1.5, "배", "03 2.5", "MV_FLOW_DOWN ≥ 1 ≥ MV_FLOW_UP")
R("mvstate", "MV_FLOW_UP", 0.6, "배", "03 2.5", "")
R("mvstate", "MV_BOARD_WAIT_DAYS", 1, "일", "03 2.5", "")
R("mvstate", "MV_CROSS_PREP_DAYS", {"SOLO": 0, "COURIER": 0, "UNIT_INFANTRY": 1, "UNIT_ARCHER": 1,
                                    "UNIT_CAVALRY": 2, "UNIT_SIEGE": 3, "TRANSPORT": 2, "UNIT_NAVY": 0}, "일", "03 2.5", "")
R("mvstate", "MV_MODE_MULT", {"NORMAL": 1.0, "HASTE": 1.4, "STEALTH": 0.7, "FORCED": 1.35, "CAUTIOUS": 0.75},
  "배", "03 4.5", "HASTE > NORMAL > STEALTH, FORCED > NORMAL > CAUTIOUS")
R("mvstate", "MV_FATIGUE_SLOW_T", 70, "피로", "03 4.2", "")
R("mvstate", "MV_FATIGUE_SLOW_MULT", 0.75, "배", "03 4.2", "")
R("mvstate", "MV_INJURY_MULT", {"NONE": 1.0, "LIGHT": 0.9, "SERIOUS": 0.6},
  "배", "03 4.2 · 06 6장 (v0.2: 03 R-03-14)",
  "칸 = 06 InjuryLevel 의 NONE·LIGHT·SERIOUS. 06: 중상은 이동만 가능. "
  "치명상(CRITICAL)·위독(병 CRITICAL)은 칸이 없다 — ✕ = 03 4.2 이동 중단 상태(배율이 아니라 허용 검사로 막음, 12 P10 → 03 v0.2 수용). "
  "제약 [NONE] ≥ [LIGHT] ≥ [SERIOUS] > 0")
R("mvstate", "MV_SIZE", {"REF": 5000, "K": 0.08, "MIN": 0.70}, "", "03 4.2 size_mult",
  "size_mult = clamp(1 − K·log2(max(troops, REF)/REF), MIN, 1). 2만 0.84, 5만 0.73")
R("mvstate", "MV_NOFOOD_MULT", 0.7, "배", "03 4.2", "")
R("mvstate", "MV_MORALE_SLOW_T", 30, "사기", "03 4.2", "")
R("mvstate", "MV_MORALE_SLOW_MULT", 0.8, "배", "03 4.2", "")
R("mvstate", "MV_CARGO_MULT", 0.9, "배", "03 4.2", "TRANSPORT 기본 속도가 이미 낮다")
R("mvstate", "MV_COURIER_URGENT_MULT", 1.0, "배", "03 4.2",
  "급보는 프로파일 기본 속도(200)로 이미 빠르다. 두 번 곱하지 않게 1.0")
R("mvstate", "MV_RELAY_MULT", 1.5, "배", "03 6.3", "역참 대로 위 전령 300리/일")
R("mvstate", "MV_RETREAT_MULT", 1.2, "배", "03 4.12", "11과 공동. 11 미정이라 12 제안값")
R("mvstate", "MV_GATE_CHECK_DAYS", {"OWN": 0, "ALLIANCE": 0, "VASSAL": 0, "NEUTRAL": 1, "TRUCE": 1, "WAR": 2},
  "일", "03 4.8", "개인 검문 대기")

R("mvcost", "MV_TRAVEL_COST_DAY", 1, "금/일", "03 4.10", "숙박 노드에서만. 종사 급여 20 = 한 달 20일 여행")
R("mvcost", "MV_FATIGUE_GAIN", {"NORMAL": 2.5, "HASTE": 6.0, "STEALTH": 3.5, "FORCED": 5.0, "CAUTIOUS": 2.0},
  "피로/일", "03 4.10", "HASTE > NORMAL, FORCED > NORMAL. 보통 이동 28일이면 피로 70(감속)")
R("mvcost", "MV_STEALTH_ROAD_COST", {"HIGHWAY": 1.0, "ROAD": 0.3, "TRAIL": 0.0, "PLANK": 0.0, "WATER": 0.5},
  "일 상당", "03 4.5", "잠행이 대로를 피하는 정도")
R("mvcost", "MV_PATH_RISK_W", {"FASTEST": 2, "BALANCED": 8, "SAFEST": 25}, "일/위험 1.0", "03 4.6",
  "BALANCED: 습격 확률 10% 를 피하려고 0.8일 돌아감")
R("mvcost", "MV_HOSTILE_NODE_COST", 3, "일", "03 4.6", "")
R("mvcost", "MV_SEARCH_DAYS", 3, "일", "03 9", "")
R("mvcost", "MV_FOLLOW_LOSE_DAYS", 2, "일", "03 9", "")
R("mvcost", "MV_COURIER_MAX_RETARGET", 3, "회", "03 6.3", "")
R("mvcost", "COURIER_URGENT_COST", 30, "금/통", "03 6.3 (신규 키)", "급보 1통. 발신자 개인 재물 또는 관할 도시 금")
R("mvcost", "MV_ESCORT_COST_DAY", 3, "금/일·수행원 1명", "03 9 mov_escort_hire (신규 키)", "")

R("mvcontact", "MV_CONTACT_LI", {"UNIT-UNIT": 10, "UNIT-PERSON": 5, "PERSON-PERSON": 3, "COURIER-UNIT": 5, "COURIER-PERSON": 0},
  "리", "03 5.2", "전령과 개인은 접촉하지 않음(가로채기는 04 판정)")
R("mvcontact", "MV_FACE_LI", 1, "리", "03 5.3", "")
R("mvcontact", "MV_EVADE_IGNORE_DAYS", 3, "일", "03 4.12", "")
R("mvcontact", "MV_ESCAPE_OFFSET_LI", 15, "리", "03 4.12", "")
R("mvcontact", "MV_SIGHT_LI", {"SOLO": 15, "UNIT": 30, "COURIER": 10, "CITY": 40, "GATE": 50, "FORT": 50, "PORT": 40, "FERRY": 30},
  "리", "03 7.1 (v0.2: 거점 칸 4개, 03 R-03-8)",
  "MV_SIGHT_LI[UNIT] ≥ MV_CONTACT_LI[UNIT-UNIT]. 거점 칸은 수비 병력이 있을 때만(03 7.1). 관문·요새는 망루가 있는 길목이라 도시보다 넓게(03 2.1 '넓음'), "
  "항구는 도시와 같게, 나루는 수비대가 작아 좁게. Node.sight_mod 는 이 값에 더하는 리 수(높은 곳·망루)")
R("mvcontact", "MV_STAY_DETECT", 0.15, "배/일", "03 4.8 · 11 v1.1 N18 (11 소유 키)",
  "11 확정값 인용(11 v1.1 N18, 6.0 K60) — JSON 은 cited 칸(8장). 12 v0.2 초안 0.10 은 버림. 적지 노드에 머무는 날마다 '진입 발각 확률 × 0.15' 로 다시 판정. "
  "진입 발각 25%(도시 기본) 노드면 하루 3.75%, 10일 머물면 누적 32%, 30일이면 68% — 오래 숨어 있을수록 진입 한 번보다 위험해진다", owner="11")
R("mvcontact", "MV_SIGHT_TERRAIN", {"PLAIN": 1.2, "HILL": 1.0, "MOUNTAIN": 0.6, "FOREST": 0.5, "MARSH": 0.9, "RIVER": 1.1, "DESERT": 1.4},
  "배", "03 7.1", "")
R("mvcontact", "MV_SCOUT_SIGHT_MULT", 2.0, "배", "03 7.1", "경계 행군·정찰")
R("mvcontact", "MV_CONSP", {"SOLO": 0.5, "STEALTH": 0.2, "UNIT": 1.0, "COURIER": 0.4}, "", "03 7.2",
  "부대는 × (troops/5000)^0.3 (size_mult_consp)")
R("mvcontact", "MV_FIRST_SEEN_KEEP", 3, "일", "03 7.2", "")
R("mvcontact", "MV_RECOG_FAME", 200, "명성", "03 5.7", "명성 0~1000(07). 등장 명성 250 이상은 처음부터 얼굴이 알려짐")

R("mvbandit", "MV_BANDIT_BASE", {"HIGHWAY": 0.0012, "ROAD": 0.0025, "TRAIL": 0.007, "PLANK": 0.0045, "WATER": 0.0012},
  "확률/일", "03 5.6", "치안 100 기준 값(치안이 낮으면 W_BANDIT_ORDER 로 커짐)")
R("mvbandit", "MV_BANDIT_TERRAIN", {"PLAIN": 0.8, "HILL": 1.0, "MOUNTAIN": 1.5, "FOREST": 1.5, "MARSH": 1.2, "RIVER": 1.0, "DESERT": 1.0},
  "배", "03 5.6", "")
R("mvbandit", "MV_BANDIT_SEASON", {"SPRING": 1.0, "SUMMER": 1.0, "AUTUMN": 0.9, "WINTER": 1.3}, "배", "03 5.6", "겨울 굶주림")
R("mvbandit", "W_BANDIT_ORDER", 3.0, "", "03 5.6", "치안 0이면 ×4, 50이면 ×2.5, 100이면 ×1")
R("mvbandit", "W_BANDIT_HIDEOUT", 1.0, "", "03 5.6", "")
R("mvbandit", "MV_BANDIT_HIDEOUT_RADIUS", 5, "일", "03 5.6", "")
R("mvbandit", "MV_BANDIT_TROOP_IMMUNE", 300, "명", "03 5.6", "")
R("mvbandit", "MV_SUPPRESS_AMOUNT", 0.5, "", "03 5.6", "")
R("mvbandit", "MV_SUPPRESS_DAYS", 90, "일", "03 5.6", "")
R("mvbandit", "MV_ATTACKER_RISK_MULT", {"UP": 2.0, "SURGE": 4.0}, "배", "03 5.6 (v0.3, 03 R-03-8)",
  "08 road_attacker 가 붙은 지역 길의 산적 위험 배율. 제약 SURGE ≥ UP > 1. 치안 50 개인 습격 확률(6.2 D): 일반 길 이웃 도시 1.9% → UP 3.7% · SURGE 7.3%, 산길 180리 13.7% → 25.8% · 45.7%. "
  "UP 은 이미 위험한 산길·잔도를 위험 등급 中 → 上 으로 올려 AI 가 돌아가게 하고(02 MOVE_SAFE_GAP), SURGE 는 평소 下 인 일반 길까지 中 으로 올림")
R("mvbandit", "MV_BANDIT_LOSS", {"TOLL": 0.3, "ROBBED": 0.7, "ITEM_P": 0.2}, "비율", "03 5.6 (신규 키)",
  "재물 내줌 30%, 싸워 짐 70% + 보물 1개 20%")

R("mvinfo", "MV_RUMOR_RADIUS", {"1": 2, "2": 6, "3": 15, "4": 40, "5": 9999}, "일(RUMOR 프로파일)", "03 6.2",
  "크기 5 = 천하. 이웃 도시 소문 약 5일")
R("mvinfo", "MV_RUMOR_KEEP", 30, "건", "03 6.5", "재야 저장 상한")
R("mvinfo", "MV_INFO_NOISE", {"O1": 0.30, "O2": 0.15, "O3": 0.05, "O4": 0.0}, "± 비율", "03 7.4", "O1 ≥ O2 ≥ O3 ≥ 0, O4 = 0")
R("mvinfo", "MV_INFO_ROUND", {"O1": 1000, "O2": 500, "O3": 100, "O4": 1}, "단위", "03 7.4", "")
R("mvinfo", "MV_INFO_BUCKET_DAYS", 10, "일", "03 7.4", "")
R("mvinfo", "MV_RUMOR_EXAGGERATE", 1.2, "배", "03 7.4", "소문은 20% 부풀려짐")
R("mvinfo", "MV_SIGHTING_REFRESH_DAYS", 3, "일", "03 7.5", "13 성능 측정 후 조정")
R("mvinfo", "MV_SIGHTING_KEEP", 60, "일", "03 7.5", "")
R("mvinfo", "MV_LINT_RATIO", {"MIN": 1.0, "MAX": 2.5}, "길이/직선거리", "03 3.5", "지도 작성자 권장값")

R("mapscale", "MAP_NEIGHBOR_LI", {"MIN": 120, "MEDIAN": 250, "MAX": 450}, "리", "03 3.6 (지도 작성 지침)",
  "이웃 도시 사이 길 길이 목표. 개인 2~8일, 보병 4~15일(03 R-03-8). 6.2 E: 대로 150~450리, 일반 길 120~410리, 산길·산지 60~200리 일 때 이 범위에 든다 — "
  "산길 이웃은 200리, 일반 길은 410리를 넘기지 않게 지도를 그린다(7.3 N6). 길 종류별 값은 MAP_NEIGHBOR_LI_ROAD")
R("mapscale", "MAP_NEIGHBOR_LI_ROAD", {"HIGHWAY": {"MIN": 150, "MAX": 450}, "ROAD": {"MIN": 120, "MAX": 410},
                                       "TRAIL": {"MIN": 60, "MAX": 200}, "PLANK": {"MIN": 50, "MAX": 130}}, "리",
  "03 L16 · R-03-19 (v0.2.3, 12 R17)",
  "이웃 도시 사이 길 길이의 길 종류별 범위. 03 v0.4.1 L16: 상한 cap = [길].MAX × MV_TERRAIN_MULT[지형][FOOT] ÷ MV_TERRAIN_MULT[기준 지형][FOOT], 기준 지형 = 대로·일반 길 PLAIN, 산길·잔도 MOUNTAIN, 수로 제외(12 P16 수용, v0.2.4). "
  "근거 = 개인 2~8일 · 보병 1만 4~15일(가을 보통): 대로·일반 길은 평지, 산길·잔도는 산지 기준(6.2 E2). MAX 는 10리 내림, MIN 은 10리 올림. "
  "HIGHWAY.MAX 는 평지 15일 거리(516리)가 아니라 MAP_NEIGHBOR_LI.MAX 450 에 맞춤. PLANK = 산지 보병 하루 9.3리 × 15일 = 139 → 130, MIN = 산지 개인 하루 20.3리 × 2일 = 40.5 → 50. "
  "03 14.2: HIGHWAY.MAX ≥ ROAD.MAX ≥ TRAIL.MAX ≥ PLANK.MAX > 0 (K53)")

# --- AI 판단 주기·반경 ---
M("period", "PERIOD", {
    "L0": {"RULER": 3, "VICEROY": 3, "GOVERNOR": 3, "OFFICER": 3, "FREE": 3, "CAPTIVE": 5},
    "L1": {"RULER": 5, "VICEROY": 7, "GOVERNOR": 7, "OFFICER": 10, "FREE": 10, "CAPTIVE": 15},
    "L2": {"RULER": "—", "VICEROY": 15, "GOVERNOR": 15, "OFFICER": 20, "FREE": 20, "CAPTIVE": 30},
    "L3": {"RULER": "—", "VICEROY": 30, "GOVERNOR": 30, "OFFICER": 30, "FREE": 30, "CAPTIVE": 30},
  }, "일", "02 7.2·12.2", "정기 재결정 주기. 유휴·트리거 판단은 따로. 군주는 L1 이상(— = 해당 없음). PERIOD[L0] ≤ [L1] ≤ [L2]")
R("radius", "STAGGER_RANGE", 10, "일", "02 7.2", "")
R("radius", "WAIT_DAYS", 2, "일", "02 8.2", "대기 후 다시 판단")
R("radius", "REACT_WAIT_DAYS", 3, "일", "02 8.9", "")
R("radius", "LOD_REFRESH_DAYS", 5, "일", "02 12.3", "")
R("radius", "R_L1", 15, "일(SOLO)", "02 12.2", "")
R("radius", "THREAT_RADIUS", 10, "일(적 부대 기준)", "02 7.3·9.1", "보병이 열흘에 오는 거리 = 이웃 도시 1~2개")
R("radius", "CAMPAIGN_RADIUS", 30, "일(보병)", "02 9.3", "")
R("radius", "RADIUS_SOCIAL", {"RULER": 10, "VICEROY": 7, "GOVERNOR": 5, "OFFICER": 5, "FREE": 20, "CAPTIVE": 0},
  "일(SOLO)", "02 11.2", "일반 장수는 외출 일수(월 10일) 안에 왕복 가능한 거리")
R("radius", "RADIUS_FEAST", 7, "일", "02 11.5", "")
R("radius", "FEAST_NOTICE_DAYS", 10, "일", "02 11.5", "")
R("radius", "K_TGT", {"L0": 8, "L1": 5, "L2": 3, "L3": 1}, "명", "02 6.5·12.2", "")
R("radius", "M_ACT", 8, "개", "02 6.5", "")
R("radius", "K_KNOWN", 10, "명", "02 11.2", "")
R("radius", "K_LORD", 5, "세력", "02 11.2", "")
R("radius", "K_FAME", 5, "명", "02 11.2", "")
R("radius", "K_ATTN", 8, "명", "02 7.3", "")
R("radius", "K_ATTN_PLAYER", 20, "명", "02 12.2", "")
R("radius", "DECISION_BUDGET", 120, "회/틱", "02 12.4",
  "시제품 시작값. 장수 600명 · 평균 주기 10일이면 하루 60회 + 트리거. 개발실 실측으로 확정")
R("radius", "INSTANT_LIMIT", {"RULER": 4, "VICEROY": 3, "GOVERNOR": 2, "OFFICER": 1, "FREE": 1, "CAPTIVE": 0},
  "회/일", "02 9.8", "")
R("radius", "ORDER_CAP", {"RULER": 8, "VICEROY": 6, "GOVERNOR": 4}, "건/회의", "02 9.5", "")
R("radius", "MAX_TARGETS", {"EXPAND": 2, "CONSOLIDATE": 1, "DEFEND": 0, "DIPLOMACY": 1, "TALENT": 1}, "도시", "02 9.3",
  "DEFEND 도 공백지는 기회 확장으로 1까지 허용(9.3 마지막 줄)")

# =====================================================================
# 4. 경제
# =====================================================================
M("citysize", "도시 규모별 상한·초기값", {
    "EC_POP_CAP":        {"SMALL": 200000, "MEDIUM": 400000, "LARGE": 800000},
    "EC_AGRI_MAX":       {"SMALL": 500, "MEDIUM": 800, "LARGE": 1000},
    "EC_COMM_MAX":       {"SMALL": 400, "MEDIUM": 700, "LARGE": 1000},
    "EC_TROOP_CAP":      {"SMALL": 20000, "MEDIUM": 40000, "LARGE": 70000},
    "EC_WALL_CAP":       {"SMALL": 1500, "MEDIUM": 2200, "LARGE": 3000},
    "EC_FAC_SLOTS":      {"SMALL": 2, "MEDIUM": 4, "LARGE": 6},
    "초기 인구":          {"SMALL": "5만~12만", "MEDIUM": "12만~25만", "LARGE": "25만~50만"},
    "초기 농업·상업":     {"SMALL": "상한의 25~45%", "MEDIUM": "상한의 25~45%", "LARGE": "상한의 30~50%"},
    "초기 금":           {"SMALL": "1천~3천", "MEDIUM": "3천~8천", "LARGE": "8천~2만"},
    "초기 군량":          {"SMALL": "3만~6만", "MEDIUM": "6만~15만", "LARGE": "15만~30만"},
    "초기 병력":          {"SMALL": "3천~8천", "MEDIUM": "8천~1.5만", "LARGE": "1.5만~3만"},
    "초기 성벽 wall_max": {"SMALL": 1000, "MEDIUM": 1500, "LARGE": 2000},
  }, "", "04 3.1 · 08 scn_city", "초기 성벽은 11 4.1 값. EC_WALL_CAP 은 증축 상한")
R("ectax", "EC_GOLD_K", 1250, "금/월", "04 3.4", "중형 도시(인구 20만·상업 350·치안 60) 월 세수 약 1,000")
R("ectax", "EC_POP_NORM", 100000, "명", "04 3.4", "")
R("ectax", "EC_COMM_W", 1.0, "", "04 3.4", "")
R("ectax", "EC_COMM_NORM", 1000, "", "04 3.4", "")
R("ectax", "EC_GOLD_FLOOR", 0.15, "", "04 3.4", "상업 0이어도 인두세 몫")
R("ectax", "EC_ORDER_MIN", 0.5, "", "04 3.4", "치안 0이면 세수 절반")
R("ectax", "EC_TAX_MULT", {"LOW": 0.7, "NORMAL": 1.0, "HIGH": 1.35}, "배", "04 3.2", "LOW < 1 < HIGH")
R("ectax", "EC_TAX_MULT_FOOD", {"LOW": 0.8, "NORMAL": 1.0, "HIGH": 1.2}, "배", "04 3.5", "군량은 덜 흔들림")
R("ectax", "EC_TAX_SUP", {"LOW": -15, "NORMAL": 0, "HIGH": 20}, "민심 목표", "04 3.2",
  "04 식은 목표 − EC_TAX_SUP. LOW 는 −15 → 목표 +15")
R("ectax", "EC_STIPEND_MULT", {"LOW": 0.75, "NORMAL": 1.0, "HIGH": 1.3}, "배", "04 3.4", "")
R("ectax", "EC_SIEGE_INCOME_MULT", 0.3, "배", "04 3.4·3.9", "")
R("ectax", "EC_TREASURER", 0.15, "", "04 5.2", "행정 100 탁지 = 수도 금 +15%")
R("ectax", "EC_GOLD_CAP", None, "", "04 3.1", "두지 않는다(6.1 검증: 지출처가 충분해 쌓이지 않음)")

R("ecfood", "EC_FOOD_K", 250000, "군량/년", "04 3.5", "중형 도시 연 수확 약 20만")
R("ecfood", "EC_AGRI_W", 1.0, "", "04 3.5", "")
R("ecfood", "EC_AGRI_NORM", 1000, "", "04 3.5", "")
R("ecfood", "EC_FOOD_FLOOR", 0.15, "", "04 3.5", "")
R("ecfood", "EC_HARVEST_SPLIT", 1, "회", "04 3.5", "수확은 7월 1일 한 번(04 기본 그대로). 계절 계획이 생긴다")
R("ecfood", "EC_SIEGE_HARVEST_MULT", 0.4, "배", "04 3.5", "")
R("ecfood", "EC_FOOD_PER_TROOP", 1.0, "군량/명·월", "04 3.4", "군량 1 = 병사 1명의 한 달 식량(단위 정의)")
R("ecfood", "EC_WINTER_FOOD", 1.2, "배", "04 3.5", "")
R("ecfood", "UNIT_FOOD", {"MARCH": 1.0, "STATION": 1.0, "FORCED": 1.3, "ENGAGED": 1.5, "SIEGE_ATTACK": 1.2, "DESERT": 1.3, "WINTER": 1.2},
  "배 (기준 1/30 군량/명·일)", "05 4.10 (신규 키)", "부대 하루 소비 = troops/30 × 해당 배율의 곱. 사막·겨울은 겹쳐 곱함")
R("ecfood", "EC_DESERT_TO_POP", 0.5, "비율", "04 3.4 (신규 키)",
  "탈주(군량 0·급료 부족)한 병사 중 그 도시 인구로 돌아가는 몫. 나머지는 산적·유민으로 사라짐. 7장 제안 P9")
R("ecfood", "EC_DISBAND_TO_POP", 1.0, "비율", "05 4.8·5.8 (신규 키)",
  "해산한 병력(항복병 중 흡수 안 한 몫 포함)이 해산한 도시 인구로 돌아가는 몫. 7장 제안 P9")
R("ecfood", "EC_SIEGE_FOOD_MULT", 1.5, "배", "05 5.6 (신규 키)",
  "농성 중 성내 하루 소비 = 수비 병력/30 × 1.5 (성 안 백성 배급 몫 포함)")
R("ecfood", "FOOD_LOW_DAYS", 5, "일", "05 4.10", "05 초기값 5일분 승인(11과 같음)")
R("ecfood", "EC_FAMINE_MORALE", 10, "사기", "04 3.4", "")
R("ecfood", "EC_DESERT_RATE", 0.05, "비율/월", "04 3.4", "")
R("ecfood", "EC_FAMINE_POP", -2.0, "배", "04 3.4", "군량 0이면 인구 증가율이 −2배(감소)")
R("ecfood", "EC_TROOP_GOLD", 0.03, "금/명·월", "04 3.3·3.4 (신규 흐름 — 7장 제안 P2)",
  "병력 금 유지비. 주둔병·부대 모두. 못 내면 그 달 사기 −5, 탈주 2%. 1만 명 = 월 300")
R("ecfood", "EC_TROOP_GOLD_SHORT", {"MORALE": 5, "DESERT": 0.02}, "", "04 3.4 (신규 키)", "")
R("ecfood", "EC_FOOD_SPOIL", {"KEEP_MONTHS": 12, "RATE": 0.05, "GRANARY_MULT": 0.5}, "", "04 3.3 (신규 흐름 — 7장 제안 P4)",
  "주둔병 12개월분을 넘는 비축은 넘는 몫의 5%가 달마다 상함(대창 있으면 2.5%). 평시 비축이 끝없이 쌓이지 않게 하는 싱크")
R("ecfood", "EC_CAPTIVE_FOOD", 1.0, "군량/명·월", "04 5.10", "")
R("ecfood", "EC_FOOD_PRICE", {"SPRING": 0.12, "SUMMER": 0.14, "AUTUMN": 0.07, "WINTER": 0.10}, "금/군량", "04 3.5",
  "가을 수확기에 싸고 보릿고개(여름)에 비쌈")
R("ecfood", "EC_TRADE_SPREAD", 0.15, "", "04 3.3", "사고팔 때 각각 ±15% (경제의 싱크)")
R("ecfood", "EC_TRADE_ADMIN", 0.4, "", "04 4.2", "행정 100이면 매매 차가 40% 줄어듦")
R("ecfood", "EC_TRADE_CAP", 40, "군량/상업 1·월", "04 4.2", "상업 350 → 월 1.4만")

R("ecpop", "EC_POP_GROWTH", 0.0025, "비율/월", "04 3.4", "기준 연 3%")
R("ecpop", "EC_GROWTH", {"A": -0.4, "B": 2.0, "MIN": -0.5, "MAX": 1.4}, "", "04 3.4 growthFactor (신규 키)",
  "growthFactor = clamp(A + B·(0.6·민심 + 0.4·치안)/100, MIN, MAX). 60·60 → 0.8(연 2.4%)")
R("ecpop", "EC_SEASON_POP", {"SPRING": 1.3, "SUMMER": 1.0, "AUTUMN": 1.0, "WINTER": 0.7}, "배", "04 3.5", "")
R("ecpop", "EC_SUP_FLIGHT", 25, "민심", "04 3.4", "")
R("ecpop", "EC_FLIGHT_RATE", 0.01, "비율/월", "04 3.4", "")
R("ecpop", "EC_SUP_BASE", 50, "민심", "04 3.4", "")
R("ecpop", "EC_SUP_GOV", 20, "민심", "04 3.4", "인망 100 태수 +20")
R("ecpop", "EC_SUP_DRIFT", 0.15, "비율/월", "04 3.4", "")
R("ecpop", "EC_ORDER_DECAY", 2.0, "치안/월", "04 3.4", "")
R("ecpop", "EC_ORDER_HIDEOUT", 0.5, "배/산채", "04 3.4", "")
R("ecpop", "EC_ORDER_WAR", 0.5, "배", "04 3.4", "THREAT_RADIUS 안에 적 부대")
R("ecpop", "EC_DEV_DECAY", 0.004, "비율/월", "04 3.4", "방치하면 연 5% 줄어듦")
R("ecpop", "EC_TRAIN_DECAY", 1.0, "훈련/월", "04 3.4", "")
R("ecpop", "EC_TRAIN_MAX", 80, "훈련", "04 3.1", "연무장 +20 → 100")
R("ecpop", "EC_UNOWNED_ORDER", 30, "치안", "04 3.8", "")
R("ecpop", "EC_UNOWNED_INCOME_MULT", 0.3, "배", "04 3.9", "")
R("ecpop", "EC_UNOWNED_MILITIA", 3000, "명", "04 3.9", "")
R("ecpop", "EC_RIOT_TROOP_LOSS", 0.10, "비율", "04 3.8", "")
R("ecpop", "EC_FALL_SUP_MULT", 0.6, "배", "04 3.9", "")
R("ecpop", "EC_FALL_ORDER_MULT", 0.5, "배", "04 3.9", "")
R("ecpop", "EC_SIEGE_SUP_DAY", 0.3, "민심/일", "04 3.9", "")
R("ecpop", "EC_FALL_RES", {"DESTROY": 0.3, "LOOT": 0.3}, "비율", "05 5.8 (신규 키)",
  "함락 시 도시 금·군량의 30% 소실, 30% 점령 부대가 노획(부대 군량·부대장 몫), 나머지 40%는 도시에 남음")
R("ecpop", "EC_FALL_FAC_P", 0.2, "확률/시설", "04 3.6", "함락 시 시설마다 파손(철거와 같음)")
R("ecpop", "EC_ROUT_LOOT", 0.5, "비율", "05 4.9 (신규 키)", "궤멸 부대의 남은 군량 중 승자 노획 몫")

R("dom", "DOM_K", {"FARM": 1.4, "MARKET": 1.4, "PATROL": 1.2, "RELIEF": 1.0, "LEVY": 1.0, "DRILL": 1.5,
                   "CHEER": 2.0, "WALL": 15, "GATE": 6, "RAMPART": 1.0, "SUPPRESS": 0.03, "ENGINE": 1.0,
                   "ROAD_FIX": 2.0, "ROAD_UP": 1.0, "BUILD": 1.0},
  "결과 단위/일 (능력 1.0)", "04 4.1", "농업·상업 점수, 치안·민심·훈련·사기 점수, 성벽 내구, suppression, 작업량")
R("dom", "DOM_W_MAIN", 0.7, "", "04 4.1", "")
R("dom", "DOM_W_SUB", 0.3, "", "04 4.1", "")
R("dom", "DOM_CROWD", 0.5, "", "04 4.1", "2명 1.33배, 3명 1.5배, 4명 1.6배 — 나눠 배치할 이유")
R("dom", "DOM_SAT_MIN", 0.05, "", "04 4.1", "")
R("dom", "DOM_SAT_EXP", 1.0, "", "04 4.1", "")
R("dom", "DOM_GOV_BONUS", 0.3, "", "04 4.1", "행정 100 태수 +30%")
M("domseason", "DOM_SEASON", {
    "FARM":    {"SPRING": 1.2, "SUMMER": 1.0, "AUTUMN": 0.8, "WINTER": 0.5},
    "WALL·GATE·RAMPART·ROAD_FIX·ROAD_UP·RELAY·BUILD": {"SPRING": 1.0, "SUMMER": 1.0, "AUTUMN": 1.0, "WINTER": 0.6},
    "그 밖": {"SPRING": 1.0, "SUMMER": 1.0, "AUTUMN": 1.0, "WINTER": 1.0},
  }, "배", "04 3.5", "")
R("dom", "DOM_COST", {"FARM": 60, "MARKET": 60, "CHEER": 60, "WALL": 80, "GATE": 50, "RAMPART": 1500, "LEVY": 300,
                      "ROAD_FIX": 100, "ROAD_UP_TRAIL": 400, "ROAD_UP_ROAD": 800, "RELAY": 600, "RELIEF_FOOD": 3000},
  "금 (RELIEF 는 군량) / 작업 1회", "04 4.2", "작업 1회 전체 비용. 중형 도시 세수 1,000 에서 장수 2명이 쉬지 않고 개발해도 월 360")
R("dom", "EC_LEVY_PER", 400, "명/작업량", "04 4.2", "능력 70이면 하루 280명, 한 번(5일)에 1,400명")
R("dom", "DOM_LEVY_SUP", 1.0, "민심/일", "04 4.2", "한 번에 민심 −5")
R("dom", "DOM_LEVY_MIN_SUP", 30, "민심", "04 4.2", "")
R("dom", "DOM_SIEGE_REPAIR", 0.5, "배", "04 4.2", "")
R("dom", "DOM_RAMPART_WORK", 300, "작업량", "04 4.2", "능력 70 한 명이 약 430일")
R("dom", "DOM_RAMPART_STEP", 250, "wall_max", "04 4.2", "")
R("dom", "DOM_UPGRADE_WORK", {"TRAIL": 60, "ROAD": 120}, "작업량", "04 3.7", "TRAIL→ROAD, ROAD→HIGHWAY")
R("dom", "DOM_SUPPRESS_RADIUS", 3, "일", "04 3.8", "")
R("dom", "DOM_MERIT_NORM", {"FARM": 15, "MARKET": 15, "PATROL": 4, "RELIEF": 3, "LEVY": 1400, "DRILL": 10, "CHEER": 4,
                            "WALL": 100, "GATE": 20, "RAMPART": 250, "SUPPRESS": 0.2, "ENGINE": 1, "ROAD_FIX": 10,
                            "ROAD_UP": 15, "BUILD": 10},
  "결과 단위", "04 4.2", "능력 70 장수가 포화 전 한 번 했을 때의 증가량 ≈ size_norm 1")
M("domtarget", "DOM_TARGET", {
    "BALANCED":   {"agri": 0.75, "comm": 0.75, "order": 0.70, "support": 0.70, "troops": 0.30, "training": 0.60, "wall": 0.80},
    "AGRARIAN":   {"agri": 0.95, "comm": 0.55, "order": 0.70, "support": 0.70, "troops": 0.25, "training": 0.50, "wall": 0.70},
    "MERCANTILE": {"agri": 0.55, "comm": 0.95, "order": 0.75, "support": 0.70, "troops": 0.25, "training": 0.50, "wall": 0.70},
    "MILITARY":   {"agri": 0.65, "comm": 0.60, "order": 0.65, "support": 0.60, "troops": 0.55, "training": 0.90, "wall": 0.80},
    "FORTIFY":    {"agri": 0.65, "comm": 0.60, "order": 0.70, "support": 0.65, "troops": 0.45, "training": 0.70, "wall": 1.00},
    "PACIFY":     {"agri": 0.70, "comm": 0.65, "order": 0.90, "support": 0.90, "troops": 0.25, "training": 0.50, "wall": 0.70},
  }, "상한 대비 비율", "04 4.2", "troops 는 EC_TROOP_CAP 대비. 실제 병력 목표는 아래 DOM_TROOP_FLOOR·위협·군량 상한과 함께")
R("dom", "DOM_TROOP_FLOOR", {"SMALL": 3000, "MEDIUM": 6000, "LARGE": 10000}, "명", "04 4.2", "")
R("dom", "DOM_THREAT_RATIO", 0.8, "배", "04 4.2", "")
R("dom", "DOM_TROOP_FOOD_CAP", 0.70, "배", "04 4.2 (신규 키 — 7장 제안 P1)",
  "병력 목표 상한 = 연 수확 기대값/12 × 0.70. 먹일 수 없는 병사는 모으지 않는다")
R("dom", "DOM_TROOP_FOOD_CAP_RICH", {"FROM_MONTHS": 12, "FULL_MONTHS": 24, "CAP": 1.0}, "월분 / 배", "04 4.2 (신규 키 — 7장 제안 P1)",
  "시전 있는 도시 금고가 지출 12개월분을 넘으면 상한이 0.70 → 24개월분에서 1.0 까지 오른다(사들인 곡물로 먹임)")
R("dom", "DOM_SKIM_MAX", 0.3, "비율", "04 4.3", "")
R("dom", "DOM_PLUNDER_WINDOW", 3, "일", "04 4.3", "")
R("dom", "DOM_PLUNDER_RATE", 0.3, "비율", "04 4.3", "EC_FALL_RES 노획과 별도로 약탈 선택 시")
R("dom", "DOM_PLUNDER_SHARE", {"UNIT_FOOD": 0.5, "LEADER_GOLD": 0.3, "DEPUTY_GOLD": 0.2}, "비율", "04 4.3", "")
R("dom", "DOM_ESCORT_SHARE", 0.1, "비율", "04 4.4", "")
R("dom", "DOM_BANDIT_LOSS", 0.3, "비율", "04 4.4", "")
R("dom", "PER_POLICY_MERIT_BONUS", 0.2, "", "04 3.2", "")

R("fac", "EC_FAC_COST", {"MARKET": 1500, "IRRIGATION": 1500, "GRANARY": 1000, "BARRACKS": 1200, "DRILL_GROUND": 1000,
                         "WORKSHOP": 1200, "LIBRARY": 2000, "INFIRMARY": 1200, "WATCHTOWER": 600, "BEACON": 800, "GUESTHOUSE": 800},
  "금", "04 3.6", "")
R("fac", "EC_FAC_WORK", {"MARKET": 30, "IRRIGATION": 30, "GRANARY": 25, "BARRACKS": 25, "DRILL_GROUND": 25,
                         "WORKSHOP": 25, "LIBRARY": 40, "INFIRMARY": 25, "WATCHTOWER": 15, "BEACON": 15, "GUESTHOUSE": 15},
  "작업량", "04 4.2", "능력 70 한 명 기준 20일 작업 2~3번")
R("fac", "EC_FAC_UPKEEP", {"MARKET": 20, "IRRIGATION": 15, "GRANARY": 10, "BARRACKS": 25, "DRILL_GROUND": 20,
                           "WORKSHOP": 20, "LIBRARY": 25, "INFIRMARY": 20, "WATCHTOWER": 5, "BEACON": 10, "GUESTHOUSE": 15},
  "금/월", "04 3.6", "")
R("fac", "EC_FAC_COMM", 200, "상업 상한", "04 3.6", "")
R("fac", "EC_FAC_AGRI", 200, "농업 상한", "04 3.6", "")
R("fac", "EC_FAC_GRANARY_FIRE", 0.5, "배", "04 3.6", "")
R("fac", "EC_FAC_TROOP", 15000, "병력 상한", "04 3.6", "")
R("fac", "EC_FAC_TRAIN", 20, "훈련 상한", "04 3.6", "")
R("fac", "EC_FAC_HEAL", 1.5, "배", "04 3.6", "")
R("fac", "EC_FAC_SIGHT", 10, "리", "04 3.6", "")
R("fac", "EC_FAC_BEACON", 0.5, "배", "04 3.6", "< 1")
R("fac", "EC_FAC_GUEST", 0.3, "", "04 3.6", "02 목적지 점수 가산(0~1 척도)")
R("fac", "EC_ENGINE_COST", {"CATAPULT": 300, "TOWER": 200, "RAM": 150}, "금/기", "04 4.2", "병기 1기 = 병기병 1천 명분(11 4.1 의 1천 명당 피해와 맞춤)")
R("fac", "EC_ENGINE_WORK", {"CATAPULT": 30, "TOWER": 20, "RAM": 15}, "작업량/기", "04 4.2", "")

R("salary", "PER_SALARY", {"0": 20, "1": 28, "2": 38, "3": 50, "4": 65, "5": 85, "6": 110, "7": 140, "8": 180},
  "금/월", "04 3.4·5.1", "등급마다 약 1.3배")
R("salary", "PER_SALARY_RULER", 250, "금/월", "04 3.4", "")
R("salary", "PER_PAYCUT_MULT", 0.5, "배", "04 3.4", "")
R("salary", "EC_FREE_LIVING", 8, "금/월", "04 3.4", "재야 생활비")
R("salary", "LIFE_LABOR_GOLD", {"BASE": 0.6, "STAT": 0.012}, "금/일", "02 8.7 life_labor (신규 키)",
  "하루 수입 = BASE + STAT × max(행정, 무용). 능력 50이면 1.2 → 10일에 12, 한 달 일하면 생활비의 4배")
R("salary", "FEAST_COST", {"BASE": 30, "PER_GUEST": 10}, "금", "02 11.5 (신규 키)", "개최자 개인 재물")
R("salary", "GIFT_UNIT", {"S": 20, "M": 60, "L": 150, "XL": 400}, "금", "02 8.2 soc_gift (신규 키)",
  "07 변화 등급 S~XL 과 짝. 받는 쪽 기준이 있으면 07이 재물 대비로 등급을 다시 매김")
R("salary", "TUITION_PER_10DAYS", 10, "금", "06 3장 사사 (신규 키)", "제자 → 스승")
R("salary", "ITEM_PRICE", {"하": 300, "중": 800, "상": 2000, "명품": 6000, "진귀품": 500}, "금", "07 life_shop · 11 2.2 (신규 키)",
  "매각은 60%. 명품은 시장에 거의 나오지 않음(08 wd_caravan)")
R("salary", "EC_SLOTH_LOSS", 0.3, "", "04 2.3", "")
R("salary", "EC_SLOTH_SKIM", 0.5, "", "04 2.3", "")

M("rank", "관직 등급표", {
    "0 종사": {"PER_TROOP_CAP": 3000, "PER_MERIT_REQ": 0, "PER_TENURE": 0, "PER_FAME_REQ": 0, "PER_QUOTA": "—", "PER_QUOTA_CITY": "—"},
    "1 부위": {"PER_TROOP_CAP": 5000, "PER_MERIT_REQ": 100, "PER_TENURE": 90, "PER_FAME_REQ": 0, "PER_QUOTA": "—", "PER_QUOTA_CITY": "—"},
    "2 교위": {"PER_TROOP_CAP": 8000, "PER_MERIT_REQ": 350, "PER_TENURE": 360, "PER_FAME_REQ": 0, "PER_QUOTA": "—", "PER_QUOTA_CITY": "—"},
    "3 중랑": {"PER_TROOP_CAP": 10000, "PER_MERIT_REQ": 800, "PER_TENURE": 720, "PER_FAME_REQ": 100, "PER_QUOTA": "—", "PER_QUOTA_CITY": "—"},
    "4 편장": {"PER_TROOP_CAP": 13000, "PER_MERIT_REQ": 1500, "PER_TENURE": 1080, "PER_FAME_REQ": 150, "PER_QUOTA": 6, "PER_QUOTA_CITY": 0.6},
    "5 장군": {"PER_TROOP_CAP": 16000, "PER_MERIT_REQ": 2500, "PER_TENURE": 1440, "PER_FAME_REQ": 250, "PER_QUOTA": 4, "PER_QUOTA_CITY": 0.3},
    "6 대장군": {"PER_TROOP_CAP": 20000, "PER_MERIT_REQ": 4000, "PER_TENURE": 2160, "PER_FAME_REQ": 350, "PER_QUOTA": 2, "PER_QUOTA_CITY": 0.15},
    "7 상장": {"PER_TROOP_CAP": 25000, "PER_MERIT_REQ": 6000, "PER_TENURE": 2880, "PER_FAME_REQ": 500, "PER_QUOTA": 1, "PER_QUOTA_CITY": 0.08},
    "8 재보": {"PER_TROOP_CAP": 30000, "PER_MERIT_REQ": 9000, "PER_TENURE": 3600, "PER_FAME_REQ": 650, "PER_QUOTA": 1, "PER_QUOTA_CITY": 0},
  }, "병력·공적·일·명성·명", "04 5.1",
  "공적 단위 가정: 표준 내정 작업 1회(d=1) ≈ 공적 10 (11 MERIT_BASE 확정 시 같은 비율로 환산). 정원 = PER_QUOTA + floor(PER_QUOTA_CITY × 도시 수)")
R("per", "PER_LIBRARY_RANK", 3, "등급", "04 3.6", "")
R("per", "PER_GOV_RANK", 3, "등급", "04 5.8", "")
R("per", "PER_VICE_RANK", 5, "등급", "04 5.8", "")
R("per", "PER_POST_RANK", {"STRATEGIST": 5, "ADVISOR": 3, "CENSOR": 4, "ENVOY_CHIEF": 3, "SPYMASTER": 4, "TREASURER": 4, "GUARD": 3}, "등급", "04 5.2", "")
R("per", "PER_POST_QUOTA", {"ADVISOR": 2}, "명", "04 5.2", "군단·세력당")
R("per", "POST_INSTANT", {"STRATEGIST": 2, "ADVISOR": 1, "CENSOR": 0, "ENVOY_CHIEF": 1, "SPYMASTER": 0, "TREASURER": 1, "GUARD": 0}, "회/일", "04 5.2", "")
R("per", "PER_PAY_WINDOW", 3, "개월", "04 5.3", "")
R("per", "PER_RECENT_DAYS", 180, "일", "04 5.3", "")
R("per", "PER_FAR_NORM", 30, "일", "04 5.3", "")
R("per", "PER_FAR_DAYS", 20, "일", "04 5.8", "")
R("per", "PER_YEAR_TOP_N", 3, "명", "04 5.5", "")
R("per", "PER_COUNCIL_PROPOSALS", 1, "건", "04 5.6", "")
R("per", "PER_OUTING", {"VICEROY": 10, "GOVERNOR": 8, "OFFICER": 10}, "일/월", "04 5.7", "보통 이동 기준 왕복 5일 거리 = 이웃 도시")
R("per", "PER_LEAVE_MAX", 30, "일", "04 5.7", "")
R("per", "PER_LEAVE_PER_YEAR", 2, "회", "04 5.7", "")
R("per", "PER_ABSENT_FORGET", 180, "일", "04 5.7", "")
R("per", "PER_CORPS_MAX", {"CITIES_PER_CORPS": 10, "MAX": 6}, "", "04 5.8",
  "군단 수 상한 = min(MAX, floor(도시 수/10)). 6 이면 대국이 사방으로 동시에 원정해 40년대 통일 시드가 15% (6.4·6.6)")
R("per", "PER_CAPITAL_COST", 3000, "금", "04 5.8", "")
R("per", "PER_CAPITAL_SUP", 10, "민심", "04 5.8", "")
R("per", "PER_CONQUEROR_BONUS", 0.3, "Fit", "04 5.8", "")
R("per", "PER_RECRUIT_COOLDOWN", 30, "일", "04 5.9", "")
R("per", "PER_DEBATE_LOSS_COOLDOWN_MULT", 2.0, "배", "04 5.9", "")
R("per", "PER_ENLIST_COOLDOWN", 90, "일", "04 5.9", "")
R("per", "PER_VISIT_NORM", 3, "회", "04 5.9 · 02 6.4", "삼고. (v0.2.5) 02 v0.4.3 6.4 식에서 방문이 이 횟수에 닿으면 은둔 감점 0. 11 v1.2.2 11.5 재계산: 1회 48%, 3회 74% — '한 번으로는 반반 아래, 세 번이면 뚜렷이 기운다'(02 6.4)를 지킴")
R("per", "PER_SECLUDE_VISIT_MULT", 1.5, "배", "04 5.9", "(v0.2.5) 쓰지 않음 — 02 v0.4.3 6.4 은둔 방문 식(방문은 은둔 감점을 덜어 내는 내용 항)에서 빠졌다(02 R-02-37 ③, 11 v1.2.2 13.5 F2). 04 5.9 가 식을 바꾸면 이 행을 지운다(R27). 값은 그대로 둠")
R("per", "PER_CAPTIVE_COOLDOWN", 15, "일", "04 5.10", "")
R("per", "PER_HOLD_MAX", 90, "일", "04 5.10", "")
R("per", "PER_WATCH_MAX", 3, "단계", "04 5.10", "")
R("per", "PER_WATCH_COST", 20, "금/월", "04 5.10", "")
R("per", "PER_CAUSE_DAYS", 180, "일", "04 5.11", "")
R("per", "PER_PAYCUT_DAYS", 90, "일", "04 5.11", "")
R("per", "PER_DEMOTE_MERIT", 0.7, "배", "04 5.11", "강등 시 공적 × 0.7")
R("per", "PER_FINE", 0.3, "비율", "04 5.11", "개인 재물의 30%")
R("per", "PER_MAX_SEVERITY", {"SLOTH": 2, "REFUSE": 2, "DISOBEY": 3, "ABSENT": 2, "EMBEZZLE": 3, "TREASON": 5}, "강도", "04 5.11",
  "사유별 정당 처벌 상한(04 5.11 강도 1~5 척도 가정)")
R("per", "PER_LEGIT_FADE", 10, "년", "04 5.12", "")
R("per", "PER_ADULT_AGE", 16, "세", "04 5.13", "07 DEBUT_MIN_AGE 와 같게")
R("per", "PER_ABSCOND_DAYS", 60, "일", "04 5.14", "")
R("per", "PER_UPRISE_FAME", 150, "명성", "04 5.14", "")
R("per", "PER_UPRISE_GOLD", 500, "금", "04 5.14", "재야가 생계 활동으로 2~3년 모아야 하는 돈")
R("per", "PER_UPRISE_TROOPS", {"PER_GOLD": 2, "PER_FAME": 5, "MAX": 8000}, "명", "04 5.14",
  "의병 = min(MAX, 2 × 쓴 금 + 5 × 명성). 금 500·명성 150 → 1,750")
R("per", "PER_UPRISE_AFF", 40, "호감", "04 5.14", "")
R("per", "PER_WANDER_MAX_DAYS", 720, "일", "04 5.14", "")
R("per", "PER_NO_RULER_DAYS", 180, "일", "04 10 X06", "")
R("per", "PER_ANNEX_RANK_CAP", 4, "등급", "04 6.9 (v0.2)", "병합 때 keep_ranks 보장이 없으면 옛 신하 등급 상한 = 편장. 5등급 이상(정원 있는 자리)은 종주 쪽 공신 몫으로 남긴다")
R("per", "PER_UPRISE_GRACE", 0, "일", "04 10 X22", "두지 않는다(6.4 검증: 신생 세력이 즉시 소멸하지 않음)")
R("per", "ORD_SLACK", 0.5, "", "04 8.2", "예상 일수 × 1.5 가 기한")
R("per", "ORD_REWARD_MAX", {"DOMESTIC": 20, "TRANSPORT": 20, "RECRUIT": 30, "ENVOY": 40, "SCHEME": 40, "SCOUT": 15, "MILITARY": 60, "DEFENSE": 40},
  "공적", "04 8.2", "표준 작업 공적(10)의 2~6배")
R("per", "RULER_TITLE_MAXRANK", {"CHIEF": 3, "PREFECT": 4, "INSPECTOR": 5, "GOVERNOR_GENERAL": 6, "DUKE": 7, "KING": 8, "EMPEROR": 8},
  "등급", "04 5.1·5.12", "04 표 값 승인")
R("per", "TITLE_CITY", {"CHIEF": 0, "PREFECT": 1, "INSPECTOR": 3, "GOVERNOR_GENERAL": 6, "DUKE": 10, "KING": 15, "EMPEROR": 15}, "도시", "04 5.12", "도시 50개 지도 기준")
R("per", "TITLE_FAME", {"CHIEF": 0, "PREFECT": 0, "INSPECTOR": 200, "GOVERNOR_GENERAL": 350, "DUKE": 500, "KING": 650, "EMPEROR": 650}, "명성", "04 5.12", "")
R("per", "FICT_SPAWN", {"TARGET_ACTIVE": 520, "FILL_YEARS": 4, "MAX_PER_YEAR": 30}, "", "07 9.1 FICT_SPAWN_PER_YEAR",
  "연초 생성 수 = clamp((TARGET − 등장 장수 수)/FILL_YEARS, 0, MAX). 6.4 검증")

R("dip", "DIP_GOODWILL_RELEASE", 15, "우호도", "04 5.10", "")
R("dip", "DIP_GOODWILL_EXEC", 25, "우호도", "04 5.10", "")
R("dip", "DIP_NOTICE_DAYS", 30, "일", "04 6.1", "")
R("dip", "DIP_AUDIENCE_DAYS", 3, "일", "04 6.2", "")
R("dip", "DIP_DEBATE_LOSS", 10, "우호도", "04 6.2", "")
R("dip", "DIP_TRUCE_MAX", 360, "일", "04 6.3", "")
R("dip", "DIP_ALLIANCE_MAX", 1080, "일", "04 6.3", "")
R("dip", "DIP_GOODWILL_GIFT", 0.01, "우호도/금 상당", "04 6.3", "1,000 상당 = +10, 한 번 최대 +30")
R("dip", "DIP_VASSAL_TRIBUTE", 0.15, "월 세수 비율", "04 6.3", "")
R("dip", "DIP_SHELTER_FOOD", 1.0, "군량/명·월", "04 6.3", "")
R("dip", "DIP_RETRY_DAYS", 90, "일", "04 6.3", "")
R("dip", "DIP_LETTER_CARGO_MAX", 3000, "금 상당", "04 6.3", "군량은 EC_FOOD_PRICE 로 환산")
R("dip", "DIP_ENVOY_RETARGET_MAX", 2, "회", "04 6.4", "")
R("dip", "DIP_GOODWILL_SPY", 20, "우호도", "04 6.4", "")
R("dip", "DIP_LETTER_PENALTY", 0.2, "효용", "04 6.5", "국서는 사절보다 설득력이 낮음")
R("dip", "DIP_REFUSE_AUDIENCE", -60, "우호도", "04 6.5", "")
R("dip", "DIP_GOODWILL_ACCEPT", 10, "우호도", "04 6.5", "")
R("dip", "DIP_THIRD_PARTY", 10, "우호도", "04 6.6", "")
R("dip", "DIP_GOODWILL_NOAID", 20, "우호도", "04 6.6", "")
R("dip", "DIP_USURP", 15, "우호도", "04 6.6", "")
R("dip", "DIP_AID_DAYS", 60, "일", "04 6.7", "")
R("dip", "DIP_GOODWILL_DRIFT", 0.05, "비율/월", "04 6.8", "")
R("dip", "DIP_GOODWILL_STEAL", 15, "우호도", "04 10 X13", "")
R("dip", "DIP_ANNEX_LORD_SHARE_MAX", 0.25, "도시 몫", "04 6.9 (12 신규 키, 7.1 P13)",
  "종주 세력이 천하 도시의 이 몫을 넘게 가졌으면 평화 병합을 제안할 수 없다(세력 균형). 6.4 F2: 제한이 없으면 60년 안 통일 6/20(G5 위반), "
  "0.35 면 7/20, 0.25 면 2/20 · 60년 독립 중앙 4, 0.15 면 60년 독립 6(G3 위반). 1.0 = 제한 없음")
R("dip", "DIP_ANNEX_MIN_DAYS", 1080, "일", "04 6.9 (v0.2)", "종속 3년 뒤부터 병합 권고. 6.4 F: 끝난 종속의 지속 년수 중앙 6년보다 짧아 독립 전에 병합 기회가 온다. 1800일로 늘리면 60년 안 통일은 줄지만(3/20) 정체 구간이 15개로 늘어 G7 이 깨짐(F2)")
R("dip", "DIP_ANNEX_MIN_DAYS_EVENT", 0, "일", "04 6.9 (v0.2, 08 C4)", "역사 항복 이벤트로 생긴 종속은 다음 날부터 권고 가능. 사절 이동 일수가 자연 지연. 제약 0 ≤ 이 값 ≤ DIP_ANNEX_MIN_DAYS")
R("dip", "DIP_ANNEX_POWER_RATIO", 2.0, "배", "04 6.9 (v0.2)", "종주 전력 ÷ 종속 전력. 복속 조건(6.4 VASSAL_RATIO 3.0)보다 낮고 독립 선언 판단 문턱(T_VASSAL_FREE_RATIO 1.35)보다 높다")
R("dip", "DIP_ANNEX_REFUSE_GOOD", 15, "우호도", "04 6.9 (v0.2)", "거절 때 우호도 하락. 포로 석방(DIP_GOODWILL_RELEASE 15)과 같은 크기")
R("dip", "DIP_ANNEX_PRESSURE_DAYS", 360, "일", "04 6.9 (v0.2) · 02 9.2.1", "거절 뒤 독립 검토에 병합 압력이 붙는 기간 = 정전 최대(DIP_TRUCE_MAX)와 같음")
R("dip", "DIP_ANNEX_SUCC_DAYS", 180, "일", "04 6.9 (v0.2)", "종속 군주 계승 뒤 병합 기회 기간 = 군주 공백 한도(PER_NO_RULER_DAYS)와 같음")
R("dip", "DIP_ANNEX_HORIZON", 36, "개월", "04 6.9 (v0.2) · 02 9.2.1", "종주 순수지 합산 기간. 3년 = DIP_ALLIANCE_MAX 와 같은 판단 시야")
R("dip", "DIP_COALITION_LEAVE_MULT", 1.5, "배", "04 6.10 (v0.2)", "연합 중도 이탈 비용 = 동맹 파기 비용 × 1.5. 제약 ≥ 1 (악명은 한 번만 계산하므로 쌍 수로 커지지 않음)")

# =====================================================================
# 5. AI 효용 점수표
# =====================================================================
R("aiw", "W_NEED", 1.0, "", "02 6.1", "욕구 항 최대 약 1.5")
R("aiw", "G_UNIT", 0.5, "", "02 6.1", "++ = 1.0, + = 0.5")
R("aiw", "W_GOAL", 0.6, "", "02 6.1", "")
R("aiw", "W_DUTY", 1.5, "", "02 6.1", "충성 65 장수 · 도시 필요 0.5 일 때 직무 항 ≈ 0.4")
R("aiw", "W_ORDER", 1.6, "", "02 6.1", "받은 임무가 개인 욕구보다 앞서는 기본값")
R("aiw", "W_REL", 0.5, "", "02 6.1", "")
R("aiw", "W_OPP", 0.8, "", "02 6.1", "")
R("aiw", "W_POL", 0.3, "", "02 6.1", "")
R("aiw", "W_COST", 0.8, "", "02 6.1", "")
R("aiw", "W_RISK", 1.5, "", "02 6.1", "× RA(0.3~1.8)")
R("aiw", "W_EXIT", 5.0, "", "02 6.1", "사실상 차단")
R("aiw", "W_C_GOLD", 0.6, "", "02 6.1 Cost", "")
R("aiw", "W_C_DAYS", 0.3, "", "02 6.1 Cost", "")
R("aiw", "W_C_FAT", 0.3, "", "02 6.1 Cost", "")
R("aiw", "COST_DAYS_NORM", 30, "일", "02 6.1", "")
R("aiw", "TRAVEL_DISC", 0.97, "/일", "02 6.1", "10일 0.74, 30일 0.40. 0 < 값 ≤ 1")
R("aiw", "W_TRAVEL_RISK", 0.6, "", "02 6.1", "")
R("aiw", "GOAL_TARGET_BONUS", 0.5, "", "02 6.1", "Goal 0~1 안에서")
R("aiw", "SELECT_BAND", 0.5, "효용", "02 6.4", "")
R("aiw", "REACT_SWAY_CAP", 0.35, "효용", "02 6.4 (v0.4.1, 11 D15 · R-02-30)",
  "반응 판단의 설득 묶음 상한: sway_eff = 값 · tanh(sway / 값). 제약 0 < 값 < SELECT_BAND (K56). 0.35 = 내용 없는 장면을 쉬운 대상(기준 +0.10)에 걸어도 설득만으로 확정이 안 되는 가장 큰 값(0.40 이면 R3 설전 완승이 쉬운 대상에서 확정). 11 사례: 인망 40 → 90 +6%p, 설전 완승 +5%p, 삼고 +7%p (상한 없음 +10 · +16 · +27%p). 6.3 G (v0.2.4)")
R("aiw", "NOISE_AMP", 0.15, "", "02 6.1", "")
R("aiw", "TAU_BASE", 0.25, "", "02 3.2", "")
R("aiw", "W_TAU_PRU", 0.5, "", "02 3.2", "신중 100 → τ 0.125")
R("aiw", "TAU_MIN", 0.08, "", "02 3.2", "> 0")
R("aiw", "INERTIA_BASE", 0.3, "", "02 3.2", "")
R("aiw", "W_IN_PRU", 0.15, "", "02 3.2", "")
R("aiw", "W_IN_ORDER", 0.2, "", "02 7.4", "")
R("aiw", "SWITCH_COST", {"DEFAULT": 0.2, "BUILD·RAMPART·ROAD_UP": 0.4, "ord_execute": 0.3}, "효용", "02 7.4", "")
R("aiw", "SWITCH_COST_TRAVEL", 0.3, "효용", "02 7.4", "")
R("aiw", "PERS_MIN", 0.25, "", "02 6.2", "> 0")
R("aiw", "W_PERS", 0.5, "", "02 6.2", "축 가중 = W_PERS/√(태그의 0 아닌 축 수) — 5.5 표")
R("aiw", "W_IDEAL", 0.3, "", "02 6.2", "")
R("aiw", "RA_BASE", 1.0, "", "02 3.2", "")
R("aiw", "W_RA_PRU", 0.4, "", "02 3.2", "")
R("aiw", "W_RA_COU", 0.4, "", "02 3.2", "")
R("aiw", "W_RA_SAFE", 0.3, "", "02 3.2", "")
R("aiw", "RA_MIN", 0.3, "", "02 3.2", "")
R("aiw", "RA_MAX", 1.8, "", "02 3.2", "")
R("aiw", "W_SH", {"AMB": 0.40, "PRD": 0.35, "COU": 0.25}, "", "02 3.2 S_honor",
  "S_honor = clamp01(0.5 + 0.5·(0.40·야망 + 0.35·자존 + 0.25·용맹)) (정규 성격값)")
R("aiw", "W_DUTY_FID", 0.4, "", "02 6.1 Duty 책임감 (신규 키)", "02 는 책임감 = 의리·충성의 조합이라고만 적음. 계수에 이름을 붙임")
R("aiw", "W_DUTY_LOY", 0.8, "", "02 6.1 Duty 책임감 (신규 키)", "책임감 = 0.4·의리⁺ + 0.8·충성/100")
R("aiw", "W_C0", {"FID": 0.35, "PRU": 0.15, "AMB": 0.20, "PRD": 0.15}, "", "02 3.2 C0", "C0 범위 −0.85~0.85")

R("need", "NEED_CURVE_EXP", 2.0, "", "02 4.2", "≥ 1")
R("need", "SENS_MIN", 0.2, "", "02 4.2", "")
R("need", "SENS_MAX", 2.0, "", "02 4.2", "")
M("needtab", "욕구 정의표 (NeedDef)", {
    "honor":  {"SENS_BASE": 0.4, "W_SENS": "S_honor 1.2", "DECAY/일": 0.006, "T_NEED_URGENT": 15, "비고": "S_honor 0~1 → 민감도 0.4~1.6"},
    "wealth": {"SENS_BASE": 0.8, "W_SENS": "탐욕 0.6", "DECAY/일": 0.006, "T_NEED_URGENT": 15, "비고": "급여·생계로 회복"},
    "power":  {"SENS_BASE": 0.7, "W_SENS": "야망 0.6", "DECAY/일": 0.004, "T_NEED_URGENT": 15, "비고": "+ W_GAP_DECAY·gap_rank·(1 + W_GAP_PRIDE·자존)"},
    "safety": {"SENS_BASE": 0.8, "W_SENS": "신중 0.4, 용맹 −0.4", "DECAY/일": "— (FOLLOW 0.10)", "T_NEED_URGENT": 25, "비고": "목표 = SAFETY_TARGET 식(5.2)"},
    "bond":   {"SENS_BASE": 0.7, "W_SENS": "사교 0.6", "DECAY/일": 0.008, "T_NEED_URGENT": 15, "비고": ""},
    "cause":  {"SENS_BASE": "HAN 1.0 · HEGEMON 0.8 · LOCAL 0.8 · HERMIT 0.9 · PRAGMATIC 0.3", "W_SENS": "의리 0.4", "DECAY/일": "— (FOLLOW 0.02)", "T_NEED_URGENT": 15, "비고": "목표 = 가치관 일치 정도 × 100"},
  }, "", "02 4.1·4.2·13.3",
  "decay_mode(02 13.3, v0.2): 공명·재물·권세·유대는 비례 감쇠(충족도 × DECAY 만큼 매일 줄어듦), 안위·대의는 목표 추종(FOLLOW, 아래 키) — 12 P6 → 02 변형 수용. "
  "정규 성격값 p̂ 을 곱함. 민감도는 SENS_MIN~SENS_MAX 로 자름")
R("need", "FOLLOW", {"safety": 0.10, "cause": 0.02}, "비율/일", "02 4.2 (v0.2)",
  "목표 추종 욕구의 하루 추종 비율. 안위는 위협이 사라지면 열흘 안에 거의 회복(1 − 0.9^10 = 65%), 대의는 세력의 대의가 바뀌어도 한 달에 45%만 따라감 — 신념은 천천히 바뀐다")
R("need", "W_RIVAL_HONOR", 0.5, "배", "02 4.1 · 07 4.6 (07 이 이름을 정한 키)",
  "숙적의 명성 상승을 알게 되면 need_honor −= W_RIVAL_HONOR × NEED_EVENT['숙적 명성 상승'][등급]. 숙적 L 급 공적이면 공명 −10 — 패배·모욕(−20)의 절반")
R("need", "NEED_GAIN", {"++": 15, "+": 6, "0": 0, "−": -6, "−−": -15}, "충족도/완료 1회", "02 4.1 (신규 키)",
  "행동 완료 때 g 기호별 변화. × clamp(소요 일수/10, 0.5, 2). 즉시 행동은 × 0.5")
R("need", "NEED_EVENT", {"급여 정상 지급(재물, 월)": "12·r", "체불(재물, 월)": "−15·(1−r)", "관직 유지(권세, 월)": "3 + 2·등급 (태수·도독 +6)", "승진(권세)": 35, "임명·관할 획득(권세)": 25,
                         "포상(공명·재물)": "15·15", "전투 승리(공명)": 20, "패배·모욕(공명)": -20, "대결 승리(공명)": 30,
                         "유대 장수 사망(유대)": -40, "교류 1회(유대)": 12, "처벌(안위)": -25,
                         "숙적 명성 상승(공명, 07 등급)": {"S": 5, "M": 10, "L": 20, "XL": 35}},
  "충족도", "02 4.1 (신규 키)", "사건으로 바뀌는 욕구 값. 숙적 행은 등급값이고 실제 감소는 × W_RIVAL_HONOR(07 4.6 등급 = 07 3장 변화 등급). 08·07 사건 키와 연결은 남은 일")
R("need", "W_GAP_DECAY", 0.01, "비율/일", "02 4.4", "gap_rank 1이면 권세 감쇠가 하루 1%p 더해짐(평형값이 약 1/4로)")
R("need", "W_GAP_PRIDE", 0.5, "", "02 4.4", "")
R("need", "RANK_GAP_NORM", 3, "등급", "02 4.4", "")
R("need", "UNFAIR_NORM", 3, "명", "02 4.4", "")
R("need", "SAFETY_TARGET", {"BASE": 90, "THREAT": 40, "BATTLE": 30, "INJURY_SEVERE": 30, "CAPTIVE": 50, "DOOM": 30, "PUNISH_MEM": 20},
  "안위 목표 감점", "02 4.1 (신규 키)", "목표 = BASE − Σ 감점×해당 정도(0~1). 매일 10%씩 목표로")
R("need", "W_FATIGUE_REST", 0.8, "", "02 4.3", "")
R("need", "W_FATIGUE_DIL", 0.4, "", "02 4.3", "")
R("need", "T_FATIGUE_BLOCK", 85, "피로", "02 4.3", "")
R("need", "FATIGUE_DAY", {"dom_work": 1.5, "grw_drill": 2.5, "grw_tactics": 1.5, "grw_scheme": 1.5, "grw_statecraft": 1.5,
                          "grw_apprentice": 1.5, "grw_read": 1.0, "grw_heal": 1.5, "life_labor": 2.0, "ord_execute": 1.5,
                          "mil_engaged": 4.0, "mil_march": 2.0, "grw_rest": {"CITY": -10, "FIELD": -4}, "ai_wait": -3},
  "피로/일", "02 4.3 · 06 (신규 키, v0.2 키 이름 02 13.9)",
  "v0.2 이름 바꿈: trn_drill → grw_drill(무예만 2.5, 병서·모략·경세는 앉아서 하는 공부라 1.5), trn_learn → grw_apprentice, "
  "life_rest_lodging·life_rest_field → grw_rest[CITY·FIELD](02 13.9: 위치로 읽음), idle_city → ai_wait(도시 노드에서만, 그 밖은 0). 이동 피로는 MV_FATIGUE_GAIN")

M("tagw", "태그 × 성격 축 가중 W_TAG[tag][axis]", {
    "MARTIAL":     {"축 수": 1, "축 가중": 0.50, "가치관": ""},
    "STUDY":       {"축 수": 1, "축 가중": 0.50, "가치관": "HERMIT +0.3"},
    "SOCIAL":      {"축 수": 1, "축 가중": 0.50, "가치관": ""},
    "WEALTH":      {"축 수": 1, "축 가중": 0.50, "가치관": "PRAGMATIC +0.3"},
    "SPEND":       {"축 수": 2, "축 가중": 0.35, "가치관": ""},
    "GLORY":       {"축 수": 2, "축 가중": 0.35, "가치관": ""},
    "POWER":       {"축 수": 1, "축 가중": 0.50, "가치관": "HEGEMON +0.3, HERMIT −0.3"},
    "DANGER":      {"축 수": 2, "축 가중": 0.35, "가치관": ""},
    "COVERT":      {"축 수": 3, "축 가중": 0.29, "가치관": ""},
    "BETRAY":      {"축 수": 3, "축 가중": 0.29, "가치관": "HAN −0.3"},
    "DUTY":        {"축 수": 2, "축 가중": 0.35, "가치관": "HAN +0.3, HERMIT −0.3"},
    "REST":        {"축 수": 2, "축 가중": 0.35, "가치관": ""},
    "TRAVEL":      {"축 수": 2, "축 가중": 0.35, "가치관": ""},
    "CONTEST":     {"축 수": 2, "축 가중": 0.35, "가치관": ""},
    "AGGRESSION":  {"축 수": 4, "축 가중": 0.25, "가치관": "HEGEMON +0.3"},
    "SECLUSION":   {"축 수": 2, "축 가중": 0.35, "가치관": "HERMIT +0.3"},
    "BENEVOLENCE": {"축 수": 2, "축 가중": 0.35, "가치관": "HAN +0.3, LOCAL +0.3"},
    "MENIAL":      {"축 수": 1, "축 가중": 0.50, "가치관": ""},
  }, "", "02 6.2·13.2",
  "부호는 02 6.2 표 그대로. 축 가중 = W_PERS/√축 수(소수 둘째 자리). Pers = max(PERS_MIN, 1 + 태그 평균(Σ 축 가중·부호·p̂ + 가치관 가중))")

R("base", "B", {"ai_wait": 0.05, "ai_propose": 0.10, "ai_set_policy": 0.20, "ord_issue": 0.20, "ord_execute": 0.30,
                "grw_rest": 0.10, "grw_drill": 0.05, "grw_tactics": 0.05, "grw_scheme": 0.05, "grw_statecraft": 0.05,
                "grw_apprentice": 0.10, "grw_read": 0.10, "grw_heal": 0.10, "life_wander": 0.05, "life_rumor": 0.05,
                "life_shop": 0.00, "life_labor": 0.05, "life_seclude": 0.20, "life_teach": 0.10, "life_quest": 0.05,
                "soc_visit": 0.10, "soc_feast": 0.00, "soc_secret": 0.00, "soc_quarrel": -0.20, "soc_gift": 0.00,
                "soc_letter": 0.05, "soc_sworn": 0.00, "soc_marriage": 0.00, "soc_mentor": 0.05, "duel_challenge": -0.10,
                "deb_challenge": -0.05, "dom_work": 0.30, "dom_transport": 0.10, "dom_skim": -0.10, "per_recruit": 0.15,
                "per_appoint": 0.10, "per_promote": 0.05, "per_punish": -0.10, "per_captive": 0.10, "per_heir": 0.00,
                "per_capital": -0.20, "per_title": 0.00, "per_enlist": 0.10, "per_uprising": -0.30, "dip_propose": 0.05,
                "dip_war": -0.20, "sch_plot": 0.00, "mil_campaign": 0.00, "mil_defend": 0.20, "cap_escape": 0.00,
                "brk_resign": -0.10, "brk_abscond": -0.30, "brk_defect": -0.20, "brk_collude": -0.20, "brk_leak": -0.20,
                "brk_rebel": -0.40, "brk_secede": -0.30, "brk_surrender": -0.30,
                "dom_plunder": -0.20, "per_council": 0.10, "per_wanted": -0.05, "dip_reply": 0.10, "dip_receive": 0.10,
                "soc_disown": -0.20, "mov_scout": 0.05},
  "효용", "02 6.1 B[a] · 13.1 base_key (v0.2 키 이름 02 8.12)",
  "B_<행동> 키. 성격 배수 전의 행동 기본값. 음수는 '이유가 있어야 하는 행동'. **표에 없는 행동 키의 B 는 0** (mov_* 이동 행동·mil_* 전투 행동은 10.7·8.10 식이 따로 있어 B 를 쓰지 않음). "
  "v0.2 이름 바꿈: trn_drill → grw_drill·grw_tactics·grw_scheme·grw_statecraft(같은 값), trn_learn → grw_apprentice, life_rest → grw_rest")
R("base", "B_HOLD", 0.10, "효용", "02 10.6", "")
R("base", "CD", {"soc_visit": 15, "soc_gift": 30, "soc_feast": 60, "soc_letter": 20, "soc_quarrel": 30, "soc_secret": 30,
                 "duel_challenge": 90, "deb_challenge": 60, "per_recruit": 30, "soc_sworn": 180, "soc_marriage": 180,
                 "soc_mentor": 90, "dip_propose": 90, "life_teach": 60},
  "일", "02 11.3 (CD_<행동>)", "같은 상대·같은 행동")
R("base", "CD_REJECT", {"DEFAULT": 60, "soc_sworn": 360, "soc_marriage": 360, "per_recruit": 30}, "일", "02 11.3", "")
R("base", "W_CD_PRD", 1.0, "", "02 11.3", "자존 100 → 쿨다운 2배")
R("base", "OPP_GRADE", {"S": 0.2, "M": 0.4, "L": 0.7}, "Opp 0~1", "08 12.7", "")
R("base", "T_TEACH_GAP", 15, "능력", "02 8.2", "")
R("base", "T_TEACH_FAME", 150, "명성", "02 8.7", "")
R("base", "T_QUARREL_AFF", -30, "호감", "02 8.2", "")
R("base", "T_SECRET_AFF", 40, "호감", "02 11.4", "")
R("base", "GOAL_INERTIA", 0.4, "효용", "02 6.3", "")
R("base", "T_GRUDGE_GOAL", 45, "원한 합", "02 6.3", "07 제약: ≤ 무게(KIN_KILLED 대) 50")
R("base", "T_GRUDGE", 60, "원한 합", "07 5.4 (07 이 이름·초기값을 정한 키)", "07 초기값 승인. 원한 라벨·포획 방침 '베어라'(02 10.7.5)의 문턱. 제약 T_GRUDGE ≤ GATE_GRUDGE(80)")

# --- 02 6.6 특기 버리기 (v0.2) ---
R("trdiscard", "W_TR_ROLE", 1.0, "", "02 6.6 (v0.2)", "지금 역할에서 쓰이는 특기를 가장 지킨다")
R("trdiscard", "W_TR_GOAL", 0.6, "", "02 6.6 (v0.2)", "생애 목표와 맞는 특기")
R("trdiscard", "W_TR_GRADE", 0.5, "", "02 6.6 (v0.2)", "× 등급/3. 3등급이면 +0.5 — 역할이 맞지 않는 고급 특기가 역할에 맞는 1등급 특기(1 + 0.17)를 이기지 못함")
R("trdiscard", "W_TR_DORMANT", 0.8, "", "02 6.6 (v0.2)",
  "휴면 특기는 역할이 맞아도(1 + 0.17 − 0.8 = 0.37) 목표만 맞는 활성 특기(0.3 + 0.17 = 0.47)보다 먼저 버린다")
M("trdiscard", "ROLE_HOOK_FIT", {
    "RULER":       {"battle·siege·unit·ambush": 0.5, "duel": 0.2, "debate·persuade": 0.8, "scheme·info·bribe": 0.6, "dom·city": 0.6, "move·sight·encounter": 0.2, "relation": 0.8, "health·exp·teach·capture": 0.4},
    "VICEROY":     {"battle·siege·unit·ambush": 1.0, "duel": 0.4, "debate·persuade": 0.5, "scheme·info·bribe": 0.6, "dom·city": 0.6, "move·sight·encounter": 0.4, "relation": 0.5, "health·exp·teach·capture": 0.4},
    "GOVERNOR":    {"battle·siege·unit·ambush": 0.5, "duel": 0.2, "debate·persuade": 0.5, "scheme·info·bribe": 0.5, "dom·city": 1.0, "move·sight·encounter": 0.2, "relation": 0.5, "health·exp·teach·capture": 0.4},
    "UNIT_LEADER": {"battle·siege·unit·ambush": 1.0, "duel": 0.8, "debate·persuade": 0.3, "scheme·info·bribe": 0.4, "dom·city": 0.1, "move·sight·encounter": 0.6, "relation": 0.2, "health·exp·teach·capture": 0.5},
    "ADVISOR":     {"battle·siege·unit·ambush": 0.4, "duel": 0.0, "debate·persuade": 1.0, "scheme·info·bribe": 1.0, "dom·city": 0.5, "move·sight·encounter": 0.3, "relation": 0.5, "health·exp·teach·capture": 0.4},
    "OFFICER":     {"battle·siege·unit·ambush": 0.6, "duel": 0.6, "debate·persuade": 0.4, "scheme·info·bribe": 0.4, "dom·city": 0.7, "move·sight·encounter": 0.4, "relation": 0.5, "health·exp·teach·capture": 0.5},
    "FREE":        {"battle·siege·unit·ambush": 0.2, "duel": 0.6, "debate·persuade": 0.5, "scheme·info·bribe": 0.4, "dom·city": 0.1, "move·sight·encounter": 1.0, "relation": 0.8, "health·exp·teach·capture": 0.7},
  }, "0~1", "02 6.6 role_fit (신규 키 — 02 가 12 에 맡긴 역할 ↔ 훅 계열 표)",
  "열 = 06 4.3 훅 키 접두어 묶음. role_fit(o, s) = 특기 s 가 가진 훅들의 이 표 값 중 최댓값. 역할: UNIT_LEADER = 출진 부대장·수비 지휘관, ADVISOR = 군사·참모 보직(04 5.2 STRATEGIST·ADVISOR), "
  "OFFICER = 그 밖의 소속 장수, 신분이 둘이면 높은 쪽. 포로는 FREE 행을 쓴다")

# --- 02 8.10 이동 모드 · 경로 선호 (v0.2) ---
R("moveai", "MOVE_HURRY_FAT_MAX", 50, "피로", "02 8.10 (v0.2)",
  "피로 50 미만일 때만 서두름. 서두름 피로 6/일이면 이웃 도시(서두름 3일)를 가도 68 — 감속 문턱 MV_FATIGUE_SLOW_T(70) 아래에서 도착")
R("moveai", "MOVE_STEALTH_CAUTION", 70, "신중(0~100)", "02 8.10 (v0.2)", "신중 70 이상(p̂ 0.4)이면 적지 경로에서 COVERT 성질이 아니어도 잠행")
R("moveai", "MOVE_SAFE_GAP", 0.05, "route_risk", "02 8.10 (v0.2)",
  "빠른 길과 안전한 길의 route_risk 차가 0.05 × RA 를 넘으면 안전한 길. 0.05 = 위험 등급 下/中 경계(RISK_GRADE.MID_FROM)와 같게 — 화면의 등급이 한 칸 달라지는 차이면 돌아간다")

M("goalw", "생애 목표 선택 점수 GoalDef.score_inputs", {
    "G_UNIFY":    {"입력·가중": "야망 0.8, 용맹 0.3, 세력 순위 상위 0.5(1위 1.0 ~ 하위 0)", "태그 보너스": "AGGRESSION·POWER 0.6"},
    "G_PRESERVE": {"입력·가중": "신중 0.6, (−야망) 0.5, doom 0.6", "태그 보너스": "DUTY 0.6"},
    "G_RISE":     {"입력·가중": "야망 0.7, 권세 절박도 0.5, 능력 최고값/100 0.3", "태그 보너스": "DUTY·GLORY 0.5"},
    "G_DEVOTE":   {"입력·가중": "의리 0.8, 군주 호감/100 0.5, 군주 유대 0.6", "태그 보너스": "DUTY 0.6"},
    "G_SERVE":    {"입력·가중": "의리 0.5, 대의 절박도 0.6, (−야망) 0.3", "태그 보너스": "per_enlist·soc_visit 0.6"},
    "G_FOUND":    {"입력·가중": "야망 1.0, 명성/1000 0.6, 재물/1000 0.3, 따를 동료 수/3 0.4, 기본 −0.5", "태그 보너스": "per_uprising·brk_secede 0.8"},
    "G_WEALTH":   {"입력·가중": "탐욕 0.9, 재물 절박도 0.5", "태그 보너스": "WEALTH 0.6"},
    "G_FAME":     {"입력·가중": "S_honor 0.8, 자존 0.3", "태그 보너스": "GLORY·CONTEST 0.5"},
    "G_SECLUDE":  {"입력·가중": "HERMIT 1.0, (−사교) 0.4, 나이≥55 0.3", "태그 보너스": "SECLUSION·STUDY 0.7"},
    "G_AVENGE":   {"입력·가중": "원한 합/100 1.0, 자존 0.3, 용맹 0.3", "태그 보너스": "대상 관련 행동 0.8"},
    "G_HOMELAND": {"입력·가중": "LOCAL 0.8, 출신지 위협 0.5, 의리 0.3", "태그 보너스": "출신지 관련 0.6"},
    "G_MARTIAL":  {"입력·가중": "용맹 0.5, 무용/100 0.6, 자존 0.3", "태그 보너스": "MARTIAL·CONTEST 0.6"},
  }, "", "02 6.3·13.4", "성격 입력은 정규 성격값 p̂(−1~1). 태그 보너스는 Goal(a,t) 값(0~1)으로 들어감")

R("loy", "LOY_BASE", 50, "충성", "02 5.3", "")
R("loy", "W_L", {"AFF": 15, "TRU": 10, "TREAT": 15, "GAP": 15, "UNF": 10, "CAUSE": 10, "BOND": 25, "STAY": 8,
                 "MEM": 15, "TEN": 10, "RISK": 15, "PEER": 8},
  "충성 점", "02 5.3 (W_L_<항>)", "평범한 장수 목표 약 60, 아끼는 장수 75~85, 홀대·체불 25 이하")
R("loy", "W_L_INST", {"PAY": 20, "RANKUP": 8, "REWARD": 6, "PUNISH": 12, "POST": 5, "FAR": 8, "COUNCIL": 4, "COUNCIL_MISS": 3},
  "충성 점", "04 5.3 (W_L_<항>)", "제도 항. 급여 절반 체불이면 −10")
M("loy", "유대 종류별 가중 BOND_W_*", {
    "BOND_W_LOY":  {"PARENT_CHILD": 1.0, "SWORN": 1.0, "SPOUSE": 0.8, "ADOPTIVE": 0.7, "SIBLING": 0.7, "MENTOR": 0.5, "INLAW": 0.4, "KIN": 0.3, "FORMER_LORD": 0.0, "RIVAL": 0.0},
    "BOND_W_REL":  {"PARENT_CHILD": 1.0, "SWORN": 1.0, "SPOUSE": 0.9, "ADOPTIVE": 0.7, "SIBLING": 0.7, "MENTOR": 0.6, "INLAW": 0.4, "KIN": 0.3, "FORMER_LORD": 0.3, "RIVAL": -0.5},
    "BOND_W_LORD": {"PARENT_CHILD": 1.0, "SWORN": 1.0, "SPOUSE": 0.8, "ADOPTIVE": 0.7, "SIBLING": 0.6, "MENTOR": 0.5, "INLAW": 0.4, "KIN": 0.3, "FORMER_LORD": 0.5, "RIVAL": -0.3},
    "BOND_W_DP":   {"PARENT_CHILD": 1.0, "SWORN": 1.0, "SPOUSE": 0.8, "ADOPTIVE": 0.7, "SIBLING": 0.6, "MENTOR": 0.4, "INLAW": 0.3, "KIN": 0.2, "FORMER_LORD": 0.0, "RIVAL": 0.0},
  }, "0~1 가중", "02 5.3 · 9.6 · 10.3 · 11.2 (v0.2) · 07 7.2",
  "v0.1 의 BOND_W 한 행을 02 v0.2 의 네 키로 나눴다(02 13.9: 옛 BOND_W = BOND_W_LOY). 값은 07 7.2 초기값 그대로 승인 — v0.1 BOND_W 와 다른 칸(배우자 1.0 → 0.8, 사제 0.6 → 0.5, 양부자 0.8 → 0.7, 친족 0.5 → 0.3)은 07 값을 따른다. "
  "열: PARENT_CHILD·SIBLING = 혈연(01 father_id·mother_id), INLAW = 07 kin_info 인척, 나머지 = 01 BondType. "
  "BOND_W_REL[RIVAL] 은 적대 행동(다툼·결투·설전) 대상이면 +0.5 (07 7.2). 07 순서 제약 부모·자녀 = 의형제 ≥ 배우자 ≥ 양부자 ≥ 형제자매 ≥ 사제 ≥ 인척 ≥ 친족 을 6.0 에서 검사")
R("loy", "LOY_STEP_BASE", 8, "충성/월", "02 5.3", "")
R("loy", "W_L_FIDSTEP", 0.6, "", "02 5.3", "의리 100 → 월 3.2까지만 움직임")
R("loy", "BOND_NORM", 3, "명", "02 5.3", "")
R("loy", "TENURE_NORM", 60, "개월", "02 5.3", "")
R("loy", "MEM_NORM", 100, "", "02 5.3", "07 값 승인")
R("loy", "FAME_NORM", 1000, "명성", "02 9.6 · 11 1.4", "11 1.4 확정값 인용(11 v1.1 N22, 12 N2 닫음, 6.0 K60). 07 명성 범위 0~1000 과 같다. JSON 은 cited 칸(8장)", owner="11")
R("loy", "NOTO_NORM", 500, "악명", "02 9.6", "07 확인 필요")
R("loy", "STAT_NORM", 100, "능력", "02 10.1 · 11 1.4", "11 1.4 확정값 인용(11 v1.1 N22, 12 N2 닫음, 6.0 K60). JSON 은 cited 칸(8장)", owner="11")
R("loy", "DIST_NORM", 30, "일", "02 9.4", "")

R("exit", "W_DP", {"LOY": 0.60, "ALT": 0.45, "DANGER": 0.25, "GRUDGE": 0.40, "PEER": 0.15, "FID": 0.15, "BOND": 0.20,
                   "ERA": 0.05, "SWORN_FOLLOW": 0.15, "ENTRUSTED": 0.15},
  "", "02 10.3 (W_DP_<항>, v0.2 새 칸 ERA·SWORN_FOLLOW·ENTRUSTED)",
  "ALT 0.45 (v0.2, v0.1 0.35): 거부 항이 들어가자 출분이 0.95% → 0.73% 로 줄어(6.4 F2) G11(1~3%) 아래로 내려감. 0.45 면 1.52%, 0.55 면 3.04%. 대안 0.4 인 장수의 DP +0.04. "
  "ERA 0.05: 지방 분권 시대(08 9.3)에 충성 60 장수의 DP 0.24 → 0.29 — 불평 문턱(0.30) 바로 아래, 홀대가 겹치면 넘는다. "
  "SWORN_FOLLOW 0.15: 의형제가 남아 있으면 의리 100 과 같은 크기로 붙잡고, 떠나면 같은 크기로 민다. "
  "ENTRUSTED 0.15: 탁고받은 신하는 충성 35(DP 0.39, 1단계)에서도 0.24 로 0단계에 머문다. 02 13.7 제약 SWORN_FOLLOW·ENTRUSTED ≤ FID 때문에 0.15 가 상한(초안 0.30 은 위반)")
R("exit", "DP_T", {"1": 0.30, "2": 0.40, "3": 0.50, "4": 0.60, "5": 0.72}, "DP", "02 10.3",
  "충성 60 → DP 0.24(0단계), 충성 35 → 0.39(1단계), 충성 20 + 대안 0.4 → 0.62(4단계)")
R("exit", "EXIT_JUMP_MAX", 2, "단계", "02 10.3", "")
R("exit", "GATE_FID_ABSCOND", 45, "의리", "02 10.4", "")
R("exit", "GATE_FID_BETRAY", 35, "의리", "02 10.4", "≤ GATE_FID_ABSCOND")
R("exit", "GATE_GRUDGE", 80, "원한 합", "02 10.4", "07 v0.3.2 5.4 제약(한 줄): 무게(INSULT 대) 50 < 값 ≤ 무게(INSULT 특대) 80, T_GRUDGE(60) ≤ 값(6.0 K20 · K42). 80 = 위쪽 끝 — 오랜 섭정 해임(특대) 한 번으로 관문이 열린다(07 3.4). 81 이상이면 이 장면이 깨진다")
R("exit", "GATE_AMB_REBEL", 65, "야망", "02 10.4", "")
R("exit", "GATE_AMB_SECEDE", 60, "야망", "02 10.4", "")
R("exit", "GATE_DECENTRAL_DROP", 10, "야망", "02 10.4 (v0.2)", "지방 분권 시대(han_decentral = 1)에는 독립 야망 관문이 60 → 50. 보통 장수(야망 50)까지 관할을 들고 독립할 수 있게 되는 시대")
R("exit", "GATE_GREED_SKIM", 80, "탐욕(0~100)", "02 10.3 (v0.2)", "탐욕 80 이상(p̂ 0.6, 원형 기회주의자 수준)이면 이탈 단계 0~1 에서도 착복 후보")
R("exit", "WARY_NORM", 80, "기억 무게", "02 10.5 · 07 v0.3 5.5 (v0.2.3, 07 합의)",
  "wary = min(1, SUSPECT 무게 합 / 80). 07 v0.2 무게 S 10 · M 25 · L 50 · XL 80, 같은 신호는 더함, 합 상한 100: 불평 소문(S) 1건 0.13, 이간·태업(M) 1건 0.31 · 3건 0.94, "
  "밀고(L) 1건 0.63, 내통 서신 물증(XL) 1건 1 — 물증만 혼자 최대 경계, 정황(M) 두 건으로는 안 됨. 07 v0.3 5.5 제약 2 × M(50) < WARY_NORM ≤ XL(80) (K54). "
  "W_F.WARY · W_F_WARY_BORDER 는 그대로 두어 최대 경계의 감점 크기(0.8 · 국경 1.6)를 지킨다 — 신호 하나의 감점이 무게/100 (S 0.1 · M 0.25 · L 0.5 · XL 0.8). "
  "v0.2.2 까지 50 은 07 v0.1 무게 기준이라 M 두 건에 1 이 되어 L · XL 과 구별이 안 됐다. 감쇠는 07 기억 규칙")
R("exit", "ALT_MIN", 0.15, "", "02 10.4", "")
R("exit", "DILIGENCE_CAP_S2", 0.5, "성실도", "02 10.1", "")
R("exit", "W_INF", {"LOY": 0.8, "FID": 0.5, "HON": 0.3, "AFF": 0.6, "RISK": 0.5, "DEBT": 0.6}, "", "02 11.4 밀고 효용 (W_INF_<항>, v0.2 새 칸 DEBT)",
  "DEBT 0.6 = AFF 와 같은 크기: 은인(은혜 합 1.0)의 밀담은 호감 100 인 상대만큼 밀고하기 어렵다")

R("order", "W_C", {"LOY": 0.40, "TRU": 0.15, "AFF": 0.10, "AUTH": 0.20, "PRIDE": 0.30}, "", "02 10.1 (W_C_<항>)", "평범한 장수 C ≈ 0.5")
R("order", "W_REF_PUN", 0.8, "", "02 10.1",
  "v0.2: 0.6 → 0.8. v0.1 검증은 U_best_personal 을 상수 0.3 으로 뒀는데, v0.2 는 실제 최선 개인 행동 효용(0.4~0.6)을 써서 거부 쪽이 커졌다. 0.6 이면 정상 대우 야심가가 내정 임무 42% 를 거부(6.3 D 보정)")
R("order", "W_REF_SLIGHT", REF_SLIGHT, "", "02 10.1 (v0.2, 12 R4)", "U_refuse += W_REF_SLIGHT · gap_rank⁺ · p̂_pride⁺. 6.3 D: 홀대받는 자존심 센 맹장 내정 임무 거부 12%, 성실 원형 0%. 1.0 이면 맹장 51% — 홀대 한 번에 반이 거부해 너무 쉽게 깨짐")
R("order", "W_REF_DANGER", REF_DANGER, "", "02 10.1 (v0.2, 12 R4)", "U_refuse += W_REF_DANGER · Risk(임무) · RA · (1 − p̂_fidelity⁺). 6.3 D: 정상 대우 위험 임무(Risk 0.2) 거부 기회주의자 13%·야심가 50%, 성실 원형 0%. 1.2 면 기회주의자 61% — 출진 명령이 절반 넘게 깨짐. 전제: 위험을 Risk 항으로 한 번만 센다(7.1 P12)")
R("order", "D_BASE", 0.55, "", "02 10.1", "")
R("order", "W_D", {"C": 0.35, "FIT": 0.15, "EXIT": 0.40}, "", "02 10.1 (W_D_<항>)", "평범한 장수 d ≈ 0.75 (성실)")
R("order", "T_D_FULL", 0.70, "성실도", "02 10.1", "T_D_LAX < T_D_FULL")
R("order", "T_D_LAX", 0.40, "성실도", "02 10.1", "")
R("order", "DILIGENCE_UI", {"성실히": 1.0, "적당히": 0.55, "시늉만": 0.20}, "성실도", "09 5.10 · 10 8.1", "플레이어 3단계 대표값")
R("order", "M_LAX", {"M_LAX_MIN": 0.6, "M_SLOTH": 0.25}, "배", "04 2.3 · 11 1.4", "11 1.4 확정값 인용(11 v1.1 N22, 6.0 K60). 11 은 두 칸을 따로 키(M_LAX_MIN · M_SLOTH)로 둔다 — 12 는 이 묶음을 6.3 검증에만 쓰고 JSON 은 cited 칸(8장)", owner="11")
R("order", "DET_BASE", 0.15, "확률", "02 10.1", "")
R("order", "W_DET", {"WIT": 0.30, "GAP": 0.60, "DIST": 0.20}, "", "02 10.1 (W_DET_<항>)", "시늉만(결과 −75%)이면 발각 약 55%")
R("order", "W_CAP", {"SAFE": 0.6, "LOY": 0.8, "FID": 0.6, "BOND": 0.5}, "", "02 10.6 (W_CAP_<항>)", "")
R("order", "W_HEIRLESS", 1.0, "", "02 8.3", "후계자 없으면 친정 위험 2배")
R("order", "W_FAVOR", 0.3, "", "02 8.3", "")
R("order", "W_WARY", 0.6, "", "02 8.9 R03", "")

R("fac_ai", "W_DOOM", {"POW": 0.5, "LOSS": 0.15}, "", "02 9.1 (W_DOOM_<항>)", "적대 전력 = 내 전력이면 0.5, 1년 안 도시 1개 잃을 때마다 +0.15")
R("fac_ai", "OFFICER_PER_CITY_NORM", 6, "명", "02 9.1", "")
R("fac_ai", "POLICY_INERTIA", 0.3, "효용", "02 9.2", "")
R("fac_ai", "W_POL_ALIGN", 0.2, "효용", "02 9.2", "")
M("polw", "POL_W[policy][category]", {
    "EXPAND":      {"출진": 1.6, "징병": 1.4, "훈련": 1.3, "정찰": 1.3, "내정": 0.8, "수송": 1.1, "방어": 0.9, "성벽": 0.8, "사절": 0.8, "등용": 1.0},
    "CONSOLIDATE": {"출진": 0.5, "징병": 0.9, "훈련": 1.0, "정찰": 1.0, "내정": 1.5, "수송": 1.3, "방어": 1.0, "성벽": 1.1, "사절": 1.1, "등용": 1.2},
    "DEFEND":      {"출진": 0.4, "징병": 1.4, "훈련": 1.3, "정찰": 1.2, "내정": 0.9, "수송": 1.1, "방어": 1.6, "성벽": 1.5, "사절": 1.3, "등용": 1.0},
    "DIPLOMACY":   {"출진": 0.6, "징병": 1.0, "훈련": 1.0, "정찰": 1.0, "내정": 1.1, "수송": 1.0, "방어": 1.1, "성벽": 1.0, "사절": 1.7, "등용": 1.1},
    "TALENT":      {"출진": 0.7, "징병": 1.0, "훈련": 1.0, "정찰": 1.0, "내정": 1.1, "수송": 1.0, "방어": 1.0, "성벽": 1.0, "사절": 1.1, "등용": 1.7},
  }, "배", "02 9.2·9.5", "Pol = POL_W − 1. 군단 방침도 같은 표")
M("polsel", "대방침 선택 효용 (FactionPolicy)", {
    "EXPAND":      {"입력·가중": "야망 0.6, 용맹 0.3, 순위 상위 0.6, (1−doom) 0.6, G_UNIFY 0.5, 군량 여유(연 수확 대비 비축) 0.4"},
    "CONSOLIDATE": {"입력·가중": "신중 0.4, 자원 부족 1.0, 최근 1년 손실 병력 비 0.8, 기본 0.3"},
    "DEFEND":      {"입력·가중": "안위 절박도 0.6, doom 1.2, 최대 border 0.8, 신중 0.3"},
    "DIPLOMACY":   {"입력·가중": "사교 0.4, 적대 세력 수/3 0.6, 순위 하위 0.5"},
    "TALENT":      {"입력·가중": "talent 부족 1.0, 사교 0.3, 인망/100 0.3"},
  }, "", "02 9.2", "성격은 정규 성격값. 현재 방침 + POLICY_INERTIA")
R("fac_ai", "W_T", {"VAL": 1.0, "POS": 0.5, "IDEAL": 0.4, "GRUDGE": 0.4, "BACK": 0.8, "DIP": 1.5}, "", "02 9.3 (W_T_<항>)",
  "value(c) = (인구/EC_POP_CAP[대] + 상업/1000 + 농업/1000)/3, 0~1")
R("fac_ai", "T_CAMPAIGN_PWIN", {"EXPAND": 0.55, "CONSOLIDATE": 0.75, "DIPLOMACY": 0.70, "TALENT": 0.70, "DEFEND": 0.85},
  "P_win", "02 9.3 (신규 키)", "목표 점수가 양수여도 이 승률 추정 아래면 출진하지 않음. 7장 제안 P3")
R("fac_ai", "AI_TAX_BAND", {"LOW_ABOVE": 24, "NORMAL_FROM": 6, "NORMAL_TO": 18, "HIGH_BELOW": 3, "HIGH_MIN_SUP": 55},
  "월분 (금고 / 월 지출)", "02 9.4.2 (신규 키, 12 P8 → 02 v0.2 수용)",
  "태수 세율 규칙. 사이 구간은 지금 세율 유지(왔다 갔다 방지). 02 9.4.2 의 AI_TAX_BAND.high = LOW_ABOVE(넘으면 감세), .low = HIGH_BELOW(밑돌면 증세). "
  "HIGH_MIN_SUP 은 04 3.8 riot_risk 대용(민심이 이 아래면 증세 안 함)")
R("fac_ai", "W_TAX_GREED", 3, "개월", "02 9.4.2 (v0.2)",
  "탐욕 태수의 증세 경계 = HIGH_BELOW + 3·p̂_greed⁺ → 최대 6개월분(= NORMAL_FROM). 제약 HIGH_BELOW + W_TAX_GREED ≤ NORMAL_FROM (넘으면 '증세' 와 '평세' 구간이 겹침)")
R("fac_ai", "W_ANNEX_PRESSURE", 1.0, "", "02 9.2.1 (v0.2)",
  "병합 거절 뒤 DIP_ANNEX_PRESSURE_DAYS 동안 종속 군주의 독립 선언(dip_war) 효용에서 diplo_cost 를 W_ANNEX_PRESSURE·압력(0~1)만큼 덜어 냄. "
  "W_T.DIP(1.5) 의 2/3 — 거절한 군주가 독립 쪽으로 기울지만 공짜는 아님. 6.4 모델 대용값 ANNEX_PRESSURE_FREE_P")
R("fac_ai", "W_COAL", {"THREAT": 1.0, "GAP": 0.6, "HOSTILE": 0.4, "LOSS": 0.5, "RIVAL": 0.4}, "", "02 9.2.1 (v0.3, 04 6.10 격문·연합)",
  "THREAT = W_T.DIP(1.5) 의 2/3 — 위협이 연합의 주된 이유. GAP: 목표 전력 ÷ 자기 전력에서 1 을 뺀 값(최대 1)에 곱함. HOSTILE: 목표와 WAR·원한이면. "
  "LOSS: 연합에서 잃은 병력 비율(0~1)에 곱함 — 한 번 강공 실패 손실(11 P1 29%)이면 0.15 로 이탈 효용이 조금 오름. RIVAL: 다른 참가 세력의 확장(도시 증가 비율). "
  "02 13.7 제약(v0.4, 12 N8): LOSS 0.5 < W_NOTO · noto_cost(M × DIP_COALITION_LEAVE_MULT) = 1.2 × 22.5/40 = 0.675 (6.0 K49) — 연합에서 병력을 다 잃어도 악명을 무릅쓴 파기 효용이 비용을 넘지 못해, 손실만으로는 조용한 불참이 먼저")
R("fac_ai", "T_VASSAL_FREE_RATIO", 1.35, "배", "02 9.2.1 (v0.4, 12 N7)",
  "종주 전력 ÷ 자기 전력이 이 값 미만일 때만 AI 종속 군주에게 독립 선언 후보가 생김(판단 문턱, 04 6.6 성립 조건 아님 — 플레이어는 언제든 선언). "
  "6.4 모델 VASSAL_FREE_RATIO 와 같은 값이고 v0.2.2 부터 모델이 이 키를 읽음. 복속 조건(VASSAL_RATIO 3.0)에서 출발한 종주가 상대 전력의 55% 를 잃어야 열림 — 패전 한 번으로는 안 열리고 몰락에만 열림. "
  "제약 DIP_ANNEX_POWER_RATIO 2.0 > 1.35 ≥ 1 (02 13.7 · 04 15.6, 6.0 K34)")
R("fac_ai", "NOTO_COST_REF", 40, "악명", "02 9.2.1 (v0.4, 12 N8)",
  "noto_cost(Δ) = min(1, Δ / 40). = 07 6.1 FAME_L — 악명 L 한 번이 효용 비용 최대. XS 0.05 · S 0.125 · M 0.375 · 연합 이탈 M×1.5 0.5625 · L 이상 1. "
  "L 보다 작게 잡으면 동맹 파기(M)·연합 이탈(M×1.5)·맹주 이탈(L)이 같은 값으로 뭉개진다(15 면 셋 다 1). 제약 > 0 (K50)")
R("fac_ai", "W_NOTO", 1.2, "", "02 9.2.1 (v0.4, 12 N8)",
  "NotoU = W_NOTO · noto_cost · (1 + W_NOTO_FID · p̂_fidelity⁺). 11 N27 효용 층으로 읽으면 동맹 파기(M) 0.45 = 결정적, 연합 이탈 0.675, "
  "찬탈·맹주 이탈(L) 1.2 = 거의 막음, 독립 선언(S) 0.15 = 보통. 제약 W_COAL.LOSS < 0.675 (K49). 9.3 diplo_cost 안에서는 W_T.DIP 1.5 가 한 번 더 곱해짐(7.3 N11)")
R("fac_ai", "W_NOTO_FID", 0.5, "", "02 9.2.1 (v0.4, 12 N8)",
  "× p̂_fidelity⁺(0~1). 의리 100 군주는 악명 비용 1.5배. 다른 의리 계수(W_RT_FID 0.3 · W_DUTY_FID 0.4 · W_CAP.FID 0.6)와 같은 층. 제약 ≥ 0 (K50)")
R("fac_ai", "W_REGENT_BACKING", 0.10, "/명", "02 8.3 (v0.3, per_appoint DISMISS_REGENT)",
  "섭정과 유대한 소속 장수 1명당 × RA. 3명이면 0.3 — 권세 절박도 한 칸(G_UNIT 0.5)보다 작아, 지지 세력이 셋 이하인 섭정은 해임을 막지 못함")
R("fac_ai", "W_ROAD_FIX", 0.6, "", "02 9.4 보조 규칙 (v0.3)", "× 막힌 간선 비율. 필요 벡터 한 항(0~1)과 같은 척도 — 막힌 길이 절반이면 0.3")
R("fac_ai", "W_ROUTE_KEY", 1.5, "배", "02 9.4 보조 규칙 (v0.3)", "그 간선이 수도·국경 도시로 가는 경로면 W_ROAD_FIX 에 곱함")
R("fac_ai", "W_GRAIN_BUY", 0.8, "", "02 9.4 보조 규칙 (v0.3)", "× 군량 부족 비율(다음 수확까지 소비분 대비). 6.4 모델의 곡물 매입 규칙(비축 목표 12개월)과 같은 방향")
R("fac_ai", "W_PLAGUE_INFIRMARY", 0.7, "", "02 9.4 보조 규칙 (v0.3)", "역병 도시에 의원이 없으면. 필요 벡터 최댓값(1)보다 작게 — 성벽이 무너진 전선 도시는 성벽이 먼저")
R("fac_ai", "T_ORDER_MIN", 0.25, "긴급도", "02 9.5", "")
R("fac_ai", "T_FIT_MIN", 0.30, "Fit", "02 9.5", "")
R("fac_ai", "W_F", {"STAT": 1.0, "TRU": 0.4, "AFF": 0.3, "RANK": 0.3, "WARY": 0.8, "DIST": 0.3, "BUSY": 0.5}, "", "02 9.4 (W_F_<항>)", "")
R("fac_ai", "W_FAVOR_PRD", 0.5, "", "02 9.4", "")
R("fac_ai", "W_FAVOR_PRU", 0.5, "", "02 9.4", "")
R("fac_ai", "W_F_WARY_BORDER", 1.6, "", "02 9.4", "")
R("fac_ai", "W_BORDER", 1.0, "", "02 9.4", "")
R("fac_ai", "POL_CITY_W", "DOM_TARGET 비율을 그대로 씀", "", "02 9.4", "04 4.2 와 같은 표를 두 번 두지 않는다")
R("fac_ai", "W_LS", {"IDEAL": 1.0, "AFF": 0.8, "TRU": 0.5, "BOND": 0.8, "TREAT": 0.8, "PROS": 0.6, "FAME": 0.6,
                     "DIST": 0.5, "NOTO": 0.6, "GRUDGE": 1.0, "DEBT": 0.6, "FORMER": 0.5}, "", "02 9.6 (W_LS_<항>, v0.2 새 칸 DEBT·FORMER)",
  "DEBT 0.6: 은혜 입은 군주에게 가려는 힘은 호감(0.8)보다 조금 작게. FORMER 0.5: 옛 주군 세력(07 4.7 parting 부호)은 유대 1명(0.8 × BOND_W_LORD 0.5 = 0.4)과 비슷한 크기")

# --- 02 10.7 전투 중 판단 (v0.2) ---
R("battleai", "W_B_WIN", 2.0, "", "02 10.7.1 (v0.2)", "estimate_field 0.75 면 +0.5. 6.3 E: 평범한 장수는 승률 추정 0.61 부터 교전, 임무 목표면 0.34 부터. 용맹 0.44, 신중 0.78 — 성격이 교전 여부를 크게 가른다")
R("battleai", "W_B_ORDER", 0.8, "", "02 10.7.1 (v0.2)", "")
R("battleai", "W_B_GLORY", 0.5, "", "02 10.7.1 (v0.2)", "")
R("battleai", "W_B_SAFE", 1.0, "", "02 10.7.1 (v0.2)", "× h_safety × (1 − estimate_field)")
R("battleai", "W_B_DELAY", 0.3, "", "02 10.7.1 (v0.2)", "임무 기한 여유(0~1)")
R("battleai", "W_B_AMBUSH", 0.8, "", "02 10.7.1 (v0.2)", "매복 중이면 기습 보정 기대(0~1)만큼 매복 유지 쪽")
R("battleai", "W_B_TRUCE", 0.5, "", "02 10.7.1 (v0.2)", "정전·동맹 서신을 받은 쪽의 회피 가산")
R("battleai", "W_TAC_EV", 1.0, "", "02 10.7.2 (v0.2)", "기대 우세도(−1~1)")
R("battleai", "W_TAC_PERS", 0.3, "", "02 10.7.2 (v0.2)", "성격은 같은 기대 우세도 안에서 고르는 정도")
R("battleai", "W_TAC_TERRAIN", 1.0, "", "02 10.7.2 (v0.2)",
  "terrain_ok 는 조건 만족이면 0, 불가면 후보 제외 — 지금 식에서는 값이 결과를 바꾸지 않는다. 05 가 지형 '유리' 보정(+)을 두면 그때 쓰는 자리")
R("battleai", "W_TAC_KEEP", 0.15, "", "02 10.7.2 (v0.2)", "어제 전술 유지 관성 = 일상 관성(INERTIA_BASE 0.3)의 절반. 전장은 매일 바뀐다")
R("battleai", "W_TAC_NARROW_HOLD", 0.3, "", "02 10.7.2 (v0.2)", "좁은 지형 수비측 견수 가산(AI 정책, 지형 보너스 아님)")
R("battleai", "T_REARGUARD_FID", 40, "의리(0~100)", "02 10.7.2 (v0.2)", "의리 40 미만 부대장에게는 후미를 맡기지 않음(GATE_FID_BETRAY 35 근처)")
R("battleai", "T_ADVICE_GAP", 0.2, "효용", "02 10.7.3 (v0.2)", "부장이 본 최선 전술이 어제 전술보다 0.2 이상 좋아야 건의 = 기대 우세도 0.2 차이")
R("battleai", "W_ADV_TRU", 0.6, "", "02 10.7.3 (v0.2)", "신뢰 50 이면 +0.3")
R("battleai", "W_ADV_WIT", 0.8, "", "02 10.7.3 (v0.2)", "책략 20 높은 부장이면 +0.16")
R("battleai", "W_ADV_PRIDE", 0.5, "", "02 10.7.3 (v0.2)", "자존 높음(p̂ 0.6)이면 −0.3 — 신뢰 50 이하 부장의 건의는 거의 안 받음")
R("battleai", "W_ADV_PRU", 0.3, "", "02 10.7.3 (v0.2)", "신중한 부대장은 견수·퇴각 건의를 더 잘 받음")
R("battleai", "W_RT_SAFE", 1.0, "", "02 10.7.4 (v0.2)", "× h_safety × (1 − estimate_field). T_RETREAT 와 함께 — 사기·군량이 멀쩡하면 평범한 장수는 승률 0.30 아래에서 퇴각(6.3 E). 0.6 이면 자존·의리 항이 퇴각 폭(0.54)을 다 먹어 자존 0.6 장수가 승률 0 에서도 버팀")
R("battleai", "T_RETREAT", 0.63, "", "02 10.7.4 (12 신규 키, 7.1 P14)",
  "U_retreat 가 이 값을 넘으면 퇴각. 02 식에는 비교 대상이 없어 0 과 비교하면 평범한 장수가 승률 0.99 에서도 퇴각 쪽 효용이 양수가 된다. "
  "0.63 = 평범한 장수(h_safety 0.9)가 승률 0.30 아래에서 퇴각. 자존 0.6 · 수비측 의리 0.6 이면 0.10, 사수 임무(C 0.5)면 0.08, 셋이 겹치면 끝까지 버팀(6.3 E)")
R("battleai", "W_RT_MORALE", 0.3, "", "02 10.7.4 (v0.2)", "사기 동요 기준 아래면. 평범한 장수 퇴각 시작 승률 0.30 → 0.63")
R("battleai", "W_RT_FOOD", 0.25, "", "02 10.7.4 (v0.2)", "군량 부족 기준 아래면. 퇴각 시작 승률 0.30 → 0.58")
R("battleai", "W_RT_ORDER", 0.4, "", "02 10.7.4 (v0.2)", "사수 임무면 × 순응도 C. C 0.5 면 퇴각 시작 승률 0.30 → 0.08")
R("battleai", "W_RT_PRIDE", 0.3, "", "02 10.7.4 (v0.2)", "")
R("battleai", "W_RT_FID", 0.3, "", "02 10.7.4 (v0.2)", "수비측일 때만")
R("battleai", "W_PU_WIN", 0.6, "", "02 10.7.4 (v0.2)", "상대 후미 없음·약함(0~1)")
R("battleai", "W_PU_GLORY", 0.5, "", "02 10.7.4 (v0.2)", "")
R("battleai", "W_PU_RISK", 0.8, "", "02 10.7.4 (v0.2)", "매복 의심(0~1) × RA")
R("battleai", "T_PURSUE", 1.5, "", "02 10.7.4 (12 신규 키, 7.1 P14 · 02 회신)",
  "U_pursue 가 이 값을 넘으면 추격. Pers(AGGRESSION) 이 늘 1 안팎으로 더해져 0 과 비교하면 모두가 늘 추격한다. "
  "1.5 = 평범한 장수는 상대 후미가 멀쩡하면 추격하지 않고(1.25) 후미가 무너졌으면 추격(1.85), 매복 의심 0.5 가 붙으면 멈춤(1.47). "
  "용맹(공격 1.3)은 후미가 멀쩡해도 추격(1.55), 신중(0.7)은 후미가 무너져도 매복 의심이 있으면 멈춤(6.3 E)")
R("battleai", "T_ESCAPE_RISK", 0.15, "route_risk", "02 10.7.4 (v0.2)", "= 위험 등급 中/上 경계(RISK_GRADE.HIGH_FROM). '위험 上' 으로 표시되는 탈출로는 피함")
R("battleai", "W_DK_GRUDGE", 3.2, "", "02 10.7.5 (v0.2)", "× G/MEM_NORM. 원한 합 60(T_GRUDGE) 이면 +1.92 — 평범한 장수(공격 친화 1.0)도 원수는 벤다(K58). v0.2.4 1.0 → 3.2: W_DK_DEFAULT 를 A22 에 맞춰 올리면서 같은 배로 올림(6.3 E)")
R("battleai", "W_DK_ORDER", 2.0, "", "02 10.7.5 (v0.2)", "상급자 방침(베어라 · 사로잡아라). v0.2.4 0.8 → 2.0: '베어라' 방침이면 평범한 장수가 베도록(K58, 6.3 E)")
R("battleai", "W_DK_NOTO", 1.2, "", "02 10.7.5 (v0.2) · 9.2.1 (v0.4)",
  "× noto_cost(Δ) (02 v0.4 공통식). = W_NOTO — 같은 악명은 어디서나 같은 효용(K51). v0.2.1 의 0.6 은 악명 비용을 0.3 으로 가정한 값이었는데, "
  "07 6.1 에서 결투 승리 뒤 베기는 XS(2) → noto_cost 0.05. 감점: 결투 베기 0.06 · 포로 처형 S 0.15 · 명사 처형 M 0.45 (6.3 E, v0.2.2)")
R("battleai", "W_DK_TALENT", 1.2, "", "02 10.7.5 (v0.2)", "× 인재 부족도 × 패자 명성/FAME_NORM")
R("battleai", "W_DK_DEFAULT", 2.3, "", "02 10.7.5 (v0.2)",
  "성격과 상관없는 사로잡기 기본값. 02 A22 · 13.7: 원한 0 · 방침 없음 · 인재 부족도 0 에서 공격 친화가 이론 최대(Pers 2.30 = 야망·용맹·자존 100, 신중 0, 패도)여도 U_capture 2.30 > U_kill 2.24 (K57). v0.2.3 의 0.9 는 공격 친화 1.3 까지만 보았고 자존심 센 맹장(1.75)부터 사로잡기를 넘었다(6.3 E). 극단에서 차이 0.06 이라 추첨에서 가끔 벤다(A22 허용)")
R("battleai", "W_DK_VIRTUE", 0.5, "", "02 10.7.5 (v0.2)", "× Pers(BENEVOLENCE)")
R("battleai", "W_DK_AFF", 0.8, "", "02 10.7.5 (v0.2)", "")
R("battleai", "W_DK_BOND", 2.0, "", "02 10.7.5 (v0.2)", "× BOND_W_REL 합 — 의형제·혈연이면 놓아줌이 이김(K58). v0.2.4 1.0 → 2.0 (W_DK_DEFAULT 와 함께)")
R("battleai", "W_DK_DEBT", 2.0, "", "02 10.7.5 (v0.2)", "× debt(나, 패자). 은혜 갚기(빚 1)면 놓아줌이 이김(K58). v0.2.4 0.8 → 2.0 (W_DK_DEFAULT 와 함께)")
R("battleai", "T_DUEL_TRAIT", 0.4, "p̂", "02 10.7.5 (v0.2)", "05 7.5·8.5 정책표의 '높음' = p̂ 0.4 이상(원값 70)")
R("battleai", "W_SG_WALL", 0.8, "", "02 10.7.6 (v0.2)", "× 성벽 잔존 비율")
R("battleai", "W_SG_RELIEF", 0.6, "", "02 10.7.6 (v0.2)", "")
R("battleai", "W_SG_FOOD", 0.5, "", "02 10.7.6 (v0.2)", "× 성내 군량 여유(0~1)")
R("battleai", "W_SG_WIN", 2.0, "", "02 10.7.6 (v0.2)", "= W_B_WIN. 6.3 E: 성벽이 온전하면 출격은 승률 0.90 이상에서만, 성벽 30% 면 0.62, 군량이 바닥나면 0.49 부터. 원군 소식이 오면 거의 나가지 않음")
R("battleai", "W_SG_GLORY", 0.5, "", "02 10.7.6 (v0.2)", "")
R("battleai", "W_SURR_REP", 0.3, "", "02 10.7.6 (v0.2)", "권고자 세력 평판 CRUEL 이면 투항 −0.3, MAGNANIMOUS 면 +0.3")

M("relsign", "관계 항 부호 크기 s_*[a] (Rel)", {
    "방문·서신·연회 초대": {"s_aff": 0.5, "s_tru": 0.0, "s_bond": 0.5, "s_mem": 0.3, "s_fame": 0.4},
    "선물":              {"s_aff": -0.3, "s_tru": 0.4, "s_bond": 0.0, "s_mem": 0.0, "s_fame": 0.4},
    "다툼":              {"s_aff": -0.6, "s_tru": 0.0, "s_bond": -0.5, "s_mem": 0.5, "s_fame": 0.0},
    "결의·혼인":          {"s_aff": 0.5, "s_tru": 0.5, "s_bond": 0.0, "s_mem": 0.3, "s_fame": 0.3},
    "사제 청":            {"s_aff": 0.4, "s_tru": 0.0, "s_bond": 0.0, "s_mem": 0.0, "s_fame": 0.6},
    "일기토·설전 신청":    {"s_aff": -0.4, "s_tru": 0.0, "s_bond": 0.5, "s_mem": 0.5, "s_fame": 0.4},
    "밀담":              {"s_aff": 0.4, "s_tru": 0.6, "s_bond": 0.3, "s_mem": 0.2, "s_fame": 0.0},
  }, "", "02 11.2·13.1 rel_signs", "부호는 02 표 그대로, 크기만 정함. 다툼의 s_mem 은 모욕 기억에 +")
R("rel", "W_DEBT", 0.5, "", "07 5.4 (02 추가 요청)", "")
R("rel", "W_HIST", 0.4, "", "08 12.7 · 02 13.7 (v0.2)", "02 v0.2 제약 W_HIST < min(W_NEED·G_UNIT 0.5, W_GOAL 0.6). v0.1 의 1.0 은 위반이라 낮추고 HIST_NUDGE 를 올려 곱(유도 크기 0.3)은 그대로 둠")
R("rel", "HIST_NUDGE", 0.75, "", "08 12.7", "W_HIST·HIST_NUDGE = 0.3 < W_NEED·2·G_UNIT(1.0), v0.1 과 같은 크기")

# --- 08 세계 이벤트 ---
M("wd", "WD_BASE[k][season] (주 하나·계절 경계 한 번 확률)", {
    "wd_flood":       {"SPRING": 0.00, "SUMMER": 0.06, "AUTUMN": 0.04, "WINTER": 0.00},
    "wd_drought":     {"SPRING": 0.00, "SUMMER": 0.05, "AUTUMN": 0.00, "WINTER": 0.00},
    "wd_locust":      {"SPRING": 0.00, "SUMMER": 0.02, "AUTUMN": 0.02, "WINTER": 0.00},
    "wd_quake":       {"SPRING": 0.005, "SUMMER": 0.005, "AUTUMN": 0.005, "WINTER": 0.005},
    "wd_blizzard":    {"SPRING": 0.00, "SUMMER": 0.00, "AUTUMN": 0.00, "WINTER": 0.06},
    "wd_landslide":   {"SPRING": 0.00, "SUMMER": 0.03, "AUTUMN": 0.00, "WINTER": 0.00},
    "wd_harvest_good":{"SPRING": 0.00, "SUMMER": 0.00, "AUTUMN": 0.12, "WINTER": 0.00},
    "wd_harvest_bad": {"SPRING": 0.00, "SUMMER": 0.00, "AUTUMN": 0.10, "WINTER": 0.00},
    "wd_bandit_lair": {"SPRING": 0.04, "SUMMER": 0.04, "AUTUMN": 0.04, "WINTER": 0.04},
    "wd_tribe_raid":  {"SPRING": 0.00, "SUMMER": 0.00, "AUTUMN": 0.05, "WINTER": 0.05},
    "wd_caravan":     {"SPRING": 0.10, "SUMMER": 0.10, "AUTUMN": 0.10, "WINTER": 0.05},
  }, "확률", "08 8.2", "region_bias(08 12.6)·입력 배율을 곱하기 전 값. 메뚜기는 가뭄 직후 ×3. 산채는 산적 위험 상위 길 묶음에만")
M("wdsev", "재해 강도별 피해 (경 / 중 / 심)", {
    "홍수":   {"경": "농업 −10%, 인구 −1%, 비축 군량 −10%", "중": "−20%, −3%, −25%", "심": "−35%, −6%, −40%"},
    "가뭄":   {"경": "그해 수확 ×0.8", "중": "×0.6", "심": "×0.4"},
    "메뚜기": {"경": "수확 ×0.85, 비축 −5%, 민심 −3", "중": "×0.7, −10%, −6", "심": "×0.5, −20%, −10"},
    "지진":   {"경": "성벽 −10%, 인구 −0.5%", "중": "−25%, −1.5%", "심": "−40%, −3%"},
    "역병":   {"경": "기간 중 인구 −2%, 주둔병 매일 ×(1 − 0.0002)", "중": "−5%, 매일 0.0004", "심": "−10%, 매일 0.0008"},
    "풍작":   {"경": "수확 ×1.15", "중": "×1.25", "심": "×1.4"},
    "흉작":   {"경": "수확 ×0.9", "중": "×0.8", "심": "×0.7"},
  }, "", "08 8.2 강도", "강도 뽑기 확률 경 60% · 중 30% · 심 10%. (v0.2.2, 11 B7 · 04 v0.2.2 3.10) 역병 주둔병 감소는 부대와 같은 하루 비율 k_plague_troop(11 3.17, 11 소유) — 120일이면 2.4% · 4.7% · 9.2% 로 v0.2.1 표의 기간 비율과 같은 크기, 기간(60~180일)이 길수록 커짐")
R("wdp", "WD_PLAGUE_BASE", 0.01, "확률/도시·여름", "08 8.3", "")
R("wdp", "WD_PLAGUE_SPREAD", 0.15, "확률/부대·장수 1", "08 8.3", "")
R("wdp", "WD_SEVERITY_P", {"경": 0.6, "중": 0.3, "심": 0.1}, "확률", "08 8.2 (신규 키)", "")
# (v0.2.5, X07) 08 12.7 EV_PARAMS 의 이름 있는 초기값 — 08 12.7 제목대로 최종값은 12, 지금은 08 초기값 그대로 승인(6.0 K62).
# EV_BUDGET 은 개발실 실측이라 넣지 않는다. 이름 없는 값(혼담 base · 결의 계기 base · 성격 변화 ±5/±15)은 08 에 키 이름을 요청(7.3 N23).
for _k, _v, _u, _n in [
    ("EV_SCENE_PER_DAY", 2, "장면/일", "하루 연출 장면 상한. 제약 ≥ 1"),
    ("EV_CHOICE_WAIT", 1, "일", "선택지 대기. 제약 ≥ 1"),
    ("EV_LIFE_PER_OFFICER_MONTH", 1, "건/장수·월", "월초 생활 이벤트 계기 상한(08 5.3)"),
    ("EV_SCALE_LIFE", 1.0, "배", "생활 이벤트 계열 배율. 제약 > 0"),
    ("EV_SCALE_WORLD", 1.0, "배", "세계 이벤트 계열 배율. 제약 > 0"),
    ("EV_SCALE_ROAD", 1.0, "배", "길 위 이벤트 계열 배율. 제약 > 0"),
    ("HIST_WIN_FACT", 2, "개월", "역사 사실형 창 ±"),
    ("HIST_WIN_DEC", 6, "개월", "역사 결단형 창 ±"),
    ("HIST_WIN_OPP_PRE", 12, "개월", "역사 계기형 창 앞"),
    ("HIST_WIN_OPP_POST", 12, "개월", "역사 계기형 창 뒤"),
    ("EV_VISIT_RADIUS", 10, "일", "생활 이벤트 방문 반경"),
    ("EV_NEMESIS_RADIUS", 15, "일", "숙적 이벤트 반경"),
    ("EV_ROAD_BASE", 0.02, "확률/일", "길 위 이벤트. 30일 걸으면 평균 0.6회(08 7장)"),
    ("EV_ROAD_COOLDOWN", 10, "일", "길 위 이벤트 사이 최소 간격"),
    ("EV_QUEST_MAX_PER_NODE", 1, "건/노드", "노드당 동시 의뢰"),
    ("EV_QUEST_DAYS", 60, "일", "의뢰 기한"),
    ("WD_UNREST_DISASTER", 2, "배", "재해가 있는 도시의 소요 확률 배율(08 8.5)"),
    ("WD_UNREST_DAYS", 90, "일", "소요가 이만큼 이어지면 봉기"),
    ("WD_RISE_SUP", 15, "민심", "민심이 이 값 미만이면 봉기"),
    ("WD_LAIR_PCT", 0.10, "비율", "산적 위험 상위 10% 길에 1년 이상 → 산채"),
    ("WD_OMEN_BASE", 0.05, "확률/년", "연초 천문 이변. 전해 황제 교체 · 칭제면 ×3"),
    ("EV_COALITION_DAYS", 360, "일", "이벤트 연합 기한. 04 DIP_ALLIANCE_MAX 보다 크면 그 값으로 자름"),
    ("NEW_LORDS_N", 12, "세력", "가상 시나리오 군웅 수"),
]:
    R("wdp", _k, _v, _u, "08 12.7 (08 이 이름·초기값을 정한 키)", "08 초기값 승인 (v0.2.5, X07). " + _n)
R("wdp", "EV_OPP_MAX", 4, "건", "08 5.3 (08 이 이름·초기값을 정한 키)", "08 초기값 승인. 장수 한 명이 동시에 가진 계기 보정(ai_opp_bonus) 상한")

# --- UI·기타 요청 응답 ---
R("ui", "RISK_GRADE", {"MID_FROM": 0.05, "HIGH_FROM": 0.15}, "route_risk", "09 5.6 · 03 4.7 (v0.2: 09 R-09-8, 03 R-03-8)",
  "3구간: route_risk < MID_FROM → LOW(下), < HIGH_FROM → MID(中), 그 밖 → HIGH(上). route_risk = 경로 전체 습격 확률(03 4.7, 0~1). "
  "6.2 D: 대로·일반 길 이웃 도시는 下, 산길·잔도 이웃 도시와 치안 낮은 장거리는 中, 치안 무너진 산길·습격자(SURGE) 장거리는 上. "
  "같은 경계를 MOVE_SAFE_GAP(=MID_FROM)·T_ESCAPE_RISK(=HIGH_FROM)가 쓴다. v0.1 은 문자열 값이었다 — 코어가 읽을 수 있게 숫자로 바꿨다")
R("ui", "UI_AGE_RECENT_DAYS", 7, "일", "10", "D_REPORT 대표값: 이웃 도시 2일, 수도↔국경 5~10일")
R("ui", "UI_AGE_OLD_DAYS", 30, "일", "10", "")
R("ui", "UI_NEWS_PENDING_MAX_DAYS", 60, "일", "10", "MV_RUMOR_RADIUS[4] 40일보다 큼")
R("ui", "BIG_SPEND", {"CITY_STOCK_RATIO": 0.5, "PERSONAL_GOLD_RATIO": 0.3}, "비율", "10 11장 (큰 지출 문턱, X20 — 10 의 UI_CONFIRM_SPEND_RATIO 와 같은 키)",
  "(v0.2.5, X20) 한 행동이 도시 금 · 군량 중 하나라도 지금 보유량의 50% 이상을 쓰거나, 개인 지출이 소지금 30% 이상이면 확인 창. "
  "분모를 10 11장 정의(도시 보유량)에 맞췄다 — v0.2.4 의 '월 세수 대비' 칸 CITY_GOLD_RATIO 는 없앰. 10 의 UI_CONFIRM_SPEND_RATIO = BIG_SPEND.CITY_STOCK_RATIO(5.12). "
  "보유량이 0 이면 확인 창이 아니라 비용 부족으로 막힌다")


# =====================================================================
# (v0.2.5) 07 소유 초기값 — 07 12.4 (나): 값 출처는 07 10.5, 12 는 params12.json 으로 운반만 한다(X11 · R-07-9)
# 12 의 경제 · AI 모의(6.x)는 이 값을 읽지 않는다. 07 이 값을 바꾸면 6.0 K59 가 멈추므로 여기를 같이 고친다.
# =====================================================================
for _k, _v, _u, _s, _n in [
    ("REL_FORGET_DAYS", 1080, "일", "07 2.6 · 10.5 저장 상한", "기준선과 같고 유대 · 기억 · 거처가 없는 관계를 마지막 접촉 뒤 3년이면 월초에 지움"),
    ("REGENT_LONG_YEARS", 5, "년", "07 3.4 · 10.5 섭정 · 옛 주종", "섭정 재임이 이 이상이면 해임이 INSULT 특대(80) → GATE_GRUDGE(80) 관문이 한 번에 열림"),
    ("RELEASE_WINDOW", 60, "일", "07 4.7 · 10.5 섭정 · 옛 주종", "방면된 포로가 이 기간 안에 재야가 되면 FORMER_LORD RELEASED"),
    ("HIDEOUT_KNOWN_DAYS", 360, "일", "07 2.7 · 10.5 식별 · 동행", "탐문 · 사건 · 서신으로 안 거처의 유효 기간(hideout_until)"),
    ("COMPANION_STEP", 7, "일", "07 2.7 · 10.5 식별 · 동행", "동행이 이만큼 쌓일 때마다 rv_companion"),
    ("COMPANION_KNOWN_MULT", 3, "배", "07 2.7 · 10.5 식별 · 동행", "동행한 날을 알고 지낸 기간으로 이 배수만큼 셈. 제약 ≥ 1 (6.0 K61)"),
    ("FAME_BANDIT_YEAR", 5, "회/년", "07 6.1 · 10.5 명성", "산적 · 습격자 퇴치 명성을 한 장수가 1년에 받는 횟수 상한"),
    ("SUS_RUMOR_GAP", 30, "일", "07 5.5 · 10.5 관측 신호", "같은 주인 · 대상 불평 소문 SUSPECT 최소 간격"),
    ("SUS_SLANDER_GAP", 90, "일", "07 5.5 · 10.5 관측 신호", "같은 실행자 → 같은 대상 참소 SUSPECT 최소 간격"),
    ("SUS_CLEAR_DILIGENCE", 0.8, "성실도", "07 5.5 · 10.5 관측 신호", "이 성실도 이상으로 임무를 끝내면 발령자의 SUSPECT −10. 12 T_D_FULL(0.70) 위라 '성실'보다 한 단계 높아야 의심이 풀림"),
    ("DECAY_PRU", 1.0, "", "07 5.2 · 10.5 관측 신호", "SUSPECT 반감기 × (1 + DECAY_PRU · 신중⁺), 최대 2배"),
]:
    R("ownrel", _k, _v, _u, _s, "07 소유 초기값(07 12.4 (나), v0.2.5). " + _n, owner="07")

# (v0.2.5, X07) JSON 용 기계 키 — 문서 표 제목이 설명형인 행렬은 params12.json 에서 이 이름을 쓴다(8장 묶음 이름표)
_JKEY = {
    "도시 규모별 상한·초기값": "CITY_SIZE",
    "관직 등급표": "RANK_TABLE",
    "욕구 정의표 (NeedDef)": "NEED_DEF",
    "태그 × 성격 축 가중 W_TAG[tag][axis]": "W_TAG",
    "생애 목표 선택 점수 GoalDef.score_inputs": "GOAL_SCORE_INPUTS",
    "유대 종류별 가중 BOND_W_*": "BOND_W",
    "POL_W[policy][category]": "POL_W",
    "대방침 선택 효용 (FactionPolicy)": "POLICY_SELECT",
    "관계 항 부호 크기 s_*[a] (Rel)": "REL_SIGNS",
    "WD_BASE[k][season] (주 하나·계절 경계 한 번 확률)": "WD_BASE",
    "재해 강도별 피해 (경 / 중 / 심)": "WD_SEVERITY_EFFECT",
}
for _m in MATS:
    if _m["key"] in _JKEY:
        _m["jkey"] = _JKEY[_m["key"]]
