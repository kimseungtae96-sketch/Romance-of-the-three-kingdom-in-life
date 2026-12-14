# 플레이어 없는 100년 세계 검증 — 12 문서 6.4 표의 출처
# 실행: python -X utf8 -I v_world.py [시드 수] [""|noannex|norefuse]   (결과: out_world.md 또는 out_world_<변형>.md)
#
# 월 단위 근사 모델. 도시 경제는 econ.py(04 공식 + 12 값) 그대로, 장수 판단은 02 식을 월 단위로 줄인 것,
# 전투는 11 결과(공성 P1~P6 의 함락률·일수·손실률)를 공식으로 묶은 것이다.
# WM 표의 값은 "검증 모델 가정"이며 게임 키가 아니다(12 문서 6.4 에 그대로 싣는다).
import sys, math, random, statistics
sys.path.insert(0, ".")
from econ import *
from v_city import needs, MAIN_SUB, KINDS

WM = {
    "N_CITY": 50,                          # 도시 수 (01: 40~60)
    "N_FAC": 17,                           # 시작 세력 수 (01: 10~30)
    "N_OFF": 480,                          # 시작 장수 수 (01: 400~800), 85% 소속 · 15% 재야
    "SIZE_MIX": {"LARGE": 8, "MEDIUM": 22, "SMALL": 20},   # 도시 규모 구성
    "EDGE_LI": (250, 450),                 # 이웃 도시 사이 거리(리), 균등 난수
    "WORKDAYS": 18,                        # 한 달 내정 일수(성실도 1 기준). 실제 = 18 × 성실도
    "SIEGE_RATIO": (1.6, 0.8),             # 함락 50% 병력비 = 1.6 + 0.8 × 성벽 비율 (11 P1·P3·P4: 3.1배 거의 함락, 1.5배 실패)
    "SIEGE_SLOPE": 6.0,                    # 함락 확률 로짓 기울기(ln 병력비당)
    "SIEGE_DAYS": (23, 68),                # 강공 공성 일수 범위 (11 P1 23일 ~ P2 68일)
    "BLOCKADE_DAYS": 90,                   # 수비 농성 가능 일수가 이 아래면 포위(굶기기)도 고려
    "BLOCKADE_RATIO": 1.2,                 # 포위에 필요한 병력비 (원군 포함 수비 대비)
    "BLOCKADE_P": 0.85,                    # 포위 성공 확률 (11 P2: 포위 유지 함락 100%, 원군·해제 변수 몫 15% 뺌)
    "BLOCKADE_LOSS": 0.03,                 # 포위 공격측 손실 (11 P2)
    "LOSS": {"ATT_WIN": 0.17, "ATT_FAIL": 0.29, "DEF_WIN": 0.05, "DEF_FALL": 0.34},  # 강공 손실률 (11 P1·P4)
    "GARRISON_KEEP": 0.45,                 # 적과 맞닿은 도시가 출진 때 남기는 병력 비율
    "INNER_KEEP": 0.20,                    # 후방 도시가 남기는 병력 비율
    "ENGINE_SHARE": 0.25,                  # 원정군 중 병기병 비율 (11 P1: 2.5만 중 7천)
    "ENGINE_PRICE": 225,                   # 병기 1기(1천 명분) 평균 값 = (발석 300 + 충차 150)/2, EC_ENGINE_COST
    "NO_ENGINE": 1.25,                     # 병기 없으면 함락 50% 병력비 ×1.25 (11 P3: 보병만이면 함락 100% → 78%)
    "STOCK_MONTHS": 12,                    # 곡물 매입으로 채우는 비축 목표(월분)
    "RESERVE_MONTHS": 6,                   # 곡물 매입·포상 전에 금고에 남겨 두는 지출 월수
    "DISBAND_OVER": 1.1,                   # 병력이 목표의 1.1배를 넘고
    "DISBAND_FOOD_MONTHS": 6,              # 군량이 6개월분 미만이면
    "DISBAND_RATE": 0.2,                   # 초과분의 20% 를 한 달에 해산 (해산병은 EC_DISBAND_TO_POP 로 인구로)
    "SURRENDER_ABSORB": 0.3,               # 함락 도시 수비 생존병 중 승자가 흡수하는 몫(05 5.8), 나머지 해산
    "DOM_RESERVE_MONTHS": 2,               # 내정비는 급여·유지비 2개월분을 남기고 씀 (7장 제안 P8)
    "SHIP_LOSS": 0.05,                     # 세력 안 금·군량 수송 손실 (분기마다 한 번에 옮기는 근사)
    "REINF": 0.5,                          # 공격받는 도시에 인접 자기 도시가 보내는 여유 병력 비율
    "ALLY_REINF": 0.25,                    # 동맹 도시가 보내는 여유 병력 비율
    "CAPTURE": {"FLEE": 0.45, "EXEC": 0.04},              # 함락 도시 장수: 45% 탈출, 4% 처형, 나머지는 (1 − 충성/100 + 0.2) 확률로 귀순
    "ACT_P": {"RESIGN": 0.03, "DEFECT": 0.12, "SECEDE": 0.10},   # 사다리 단계(3·4·5) 도달 후 한 달에 실제로 고르는 확률
    "ENLIST_P": 0.05,                      # 재야가 한 달에 임관하는 기본 확률 (02 lord_score 근사)
    "LOY_DRIFT": 0.15,                     # 충성이 목표값으로 다가가는 한 달 비율 (02 LOY_STEP_BASE 근사)
    "DP_X_SD": 0.08,                       # 02 DP 의 원한·동료·유대 항(이 모델에 없음) 대용: 장수마다 고정 난수 오프셋의 표준편차
    "LOY_PROS": 10,                        # 세력 번성(도시 12개 이상이면 최대) 충성 가산
    "NEW_RULER_LOY": -12,                  # 군주가 바뀐 해 신하 충성 변화 (+ 새 군주 매력 보정)
    "UPRISE_P": 0.03,                      # 치안·민심 낮은 도시에서 한 달 거병 확률
    "UPRISE_ORDER": 25,                    # 거병 조건: 치안 이 값 미만
    "UPRISE_SUP": 35,                      # 거병 조건: 민심 이 값 미만
    "ALLY_BASE": 0.05,                     # 이웃 세력끼리 한 해에 동맹 맺을 기본 확률
    "ALLY_THREAT": 0.35,                   # 공동 위협(제3 세력 전력 / 둘 중 약한 쪽 전력 − 1) 1당 더하는 확률 (04 6.5 근사)
    "TRUCE_AFTER_FAIL": 0.35,              # 공성 실패 뒤 정전 확률 (기간 DIP_TRUCE_MAX)
    "LEADER_SHARE": 0.25,                  # 도시 25% 넘게 가진 세력은 '패권' 으로 보고 주변이 우선 겨냥·동맹 (W_T DIP)
    "VASSAL_RATIO": 3.0,                   # 이웃 강국 전력이 내 전력의 3배 이상이면 복속 고려
    "VASSAL_P": 0.3,                       # 그때 한 해에 복속할 확률 × (1.5 − 군주 야망/100)
    "VASSAL_MAX_CITIES": 3,                # 도시 3개 이하 세력만 복속을 고려
    "VASSAL_LEADER_CAP": 0.35,             # 도시 35% 넘게 가진 패권 세력에는 복속하지 않고 맞선다(세력 균형)
    "VASSAL_COOLDOWN": 10,                 # 독립 선언 뒤 다시 복속을 고려하기까지 년
    # (v0.2.2) 독립 선언 문턱은 게임 키 T_VASSAL_FREE_RATIO(02 v0.4 9.2.1, 12 5.9)를 읽는다. 옛 모델 키 VASSAL_FREE_RATIO 1.35 와 같은 값
    "VASSAL_FREE_ON_SUCC": 0.25,           # 종주 군주가 복속을 받은 군주와 다르면 해마다 독립 선언 확률 (v0.2 설명 정정: "바뀐 해에만" 으로 돌리면 G7 정체 구간이 생긴다, 6.4 F)
    "ANNEX_ON": True,                      # 04 6.9 종속국 평화 병합을 넣는가 (v0.2, 12 R5)
    "ANNEX_PROPOSE_P": 0.5,                # 병합 조건을 갖춘 해에 종주가 실제로 사절을 보내는 확률 (02 9.2.1 ANNEX 효용·사절 가용 근사)
    "ANNEX_ACC_FORM": "sigma",             # (v0.2.3, 11 D12) "sigma" = 수락 효용 Δ = (아래 합 − ANNEX_ACC_BASE) 를 02 6.4 p_react(Δ, τ) 로. "add" = v0.2.2 까지의 확률 덧셈(0.02~0.95 자름)
    "ANNEX_ACC_BASE": 0.5,                 # (v0.2.3) 병합 조항 자체의 손실 등 "다른 항" 의 모델 대용값. 덧셈식의 확률 x 와 σ식의 중심을 맞춤(x = 0.5 ↔ 50%)
    "FICT_DEBUT": "11",                    # (v0.2.3, 11 D13) "11" = 연초에 생기는 가상 인물을 11 v1.2 2.4 대로(잠재 상한 89 · 80 이상 1개 · 등장 16~30세 · 전성기까지 해마다 +2). "model" = v0.2.2 까지(등장 즉시 전성기 값)
    "ANNEX_PRIDE_FORM": "11",              # (v0.2.2) "11" = 11 v1.2 11.3 식 −PRIDE·(0.6·야망 + 0.4·자존)/100 (0 ~ −0.50). "model" = v0.2.1 근사 −PRIDE·(야망−50)/50 (±0.25)
    "ANNEX_ACC": {"POST": 0.30, "POWER": 0.20, "PRIDE": 0.50, "CITY": 0.08, "SUCC": 0.25},  # 종속 군주 수락 확률 = POST(대장군 보장) + POWER·ln(전력비/DIP_ANNEX_POWER_RATIO) − PRIDE·(야망−50)/50 − CITY·(도시 수−1) + 계승 기회면 SUCC. POST·PRIDE·SUCC = 11 v1.1 N21 DIP_W_ANNEX_*, POWER·CITY 는 모델 가정 (04 6.9 R12 병합판 근사)
    "ANNEX_PRESSURE_FREE_P": 0.2,          # 병합을 거절한 뒤 DIP_ANNEX_PRESSURE_DAYS 동안 해마다 더하는 독립 선언 확률 (02 W_ANNEX_PRESSURE 대용)
    "ANNEX_FOLLOW": {"BASE": 0.35, "LOY": 0.5},   # 옛 신하가 종주를 따를 확률 = BASE + LOY·충성/100 (04 6.9 4-3 R14형 근사), 나머지는 재야
    "ANNEX_RULER_RANK": 6,                 # 옛 군주가 받는 보장 등급 (04 6.9 ANNEX.params.rank, 대장군)
    "MOVE_TROOPS": 0.3,                    # 후방 → 전방 연 1회 병력 이동 비율 (군량도 함께)
    "PER_CITY_OFF": 8,                     # 도시당 장수 정원 기준 (TALENT 방침 판단에만 씀)
    "REFUSE_ON": True,                     # 02 10.1 임무 거부 항을 넣는가 (v0.2, 12 R4)
    "REF_D": (0.39, 0.15),                 # (가장 나은 개인 행동 효용 − 임무 욕구 적합) 의 평균·표준편차 — v_agent 6.3 D 측정값(정상 대우 내정 임무, 원형 8종)
    "REF_REL": 0.3,                        # 군주 신뢰·호감 근사(0~1, 02 W_C TRU·AFF 입력) — 이 모델에 관계망이 없어 상수
    "REF_IMP": 0.8,                        # 임무 중요도 imp (v_agent 와 같음)
    "REF_EST": 0.5,                        # 거부 시 처벌 추정 est (v_agent 와 같음)
    "CAMP_RISK": 0.2,                      # 출진 명령의 Risk (v_agent 6.3 D 위험 임무와 같음)
    "CAMP_ASK": 3,                         # 출진 지휘를 차례로 맡겨 보는 장수 수(통솔 순). 모두 거부하면 통솔 40 으로 출진
    "REFUSE_PUNISH_P": 0.5,                # 거부가 처벌(충성 −W_L_INST PUNISH)로 이어질 확률 — 나머지는 묵인
    "PRS_SD": 0.45,                        # 자존·신중 p̂ 표준편차 (이 모델 장수는 야망·의리만 가짐, 별도 난수열로 뽑음)
}
RANKT = {int(k.split()[0]): r for k, r in MX["관직 등급표"].items()}
REQ = {k: r["PER_MERIT_REQ"] for k, r in RANKT.items()}


def quota(rank, ncity):
    q = RANKT[rank]["PER_QUOTA"]
    return 10 ** 6 if q == "—" else q + int(RANKT[rank]["PER_QUOTA_CITY"] * ncity)


POL2DOM = {"EXPAND": "MILITARY", "DEFEND": "FORTIFY", "CONSOLIDATE": "BALANCED", "DIPLOMACY": "BALANCED", "TALENT": "BALANCED"}
POP0 = {"SMALL": 90000, "MEDIUM": 200000, "LARGE": 400000}


def logistic(x):
    return 1 / (1 + math.exp(-max(-30, min(30, x))))


class Off:
    __slots__ = ("id", "age", "life", "cmd", "adm", "cha", "war", "amb", "fid", "loy", "fac", "city", "rank", "merit",
                 "alive", "fame", "joined", "dp", "dpx", "prd", "pru", "pot", "peak")

    def __init__(self, i, rng, age=None):
        self.id = i
        self.age = age if age is not None else rng.randint(18, 55)
        self.life = 58 + rng.randint(0, 14) + rng.randint(-3, 3)
        if self.age >= self.life:
            self.life = self.age + 1 + rng.randint(0, 5)
        st = lambda: max(20, min(99, rng.gauss(56, 12)))
        self.cmd, self.adm, self.cha, self.war = st(), st(), st(), st()
        self.amb = max(0, min(100, rng.gauss(50, 18)))
        self.fid = max(0, min(100, rng.gauss(55, 18)))
        self.loy = 60.0
        self.fac = None
        self.city = None
        self.rank = 0
        self.merit = 0
        self.alive = True
        self.fame = (self.cmd + self.adm + self.cha + self.war - 200) * 2 + rng.uniform(0, 80)
        self.joined = 0
        self.dp = 0.0
        self.dpx = max(-0.15, min(0.20, rng.gauss(0, WM["DP_X_SD"])))
        self.prd = self.pru = 0.0
        self.pot = None       # (v0.2.3) 가상 인물의 잠재(11 v1.2 2.4). None 이면 능력이 자라지 않는다
        self.peak = 32

    def s(self, k):
        return getattr(self, k)


class Fac:
    def __init__(self, i, ruler, capital, kind="SCENARIO"):
        self.id = i
        self.ruler = ruler
        self.capital = capital
        self.policy = "CONSOLIDATE"
        self.alive = True
        self.camps = []
        self.founded = 0
        self.kind = kind
        self.losses_year = 0
        self.lord = None
        self.lord_ruler = None
        self.vassal_month = 0
        self.pressure_until = -1
        self.succ_month = -10 ** 6


class World:
    def __init__(self, seed):
        self.rng = rng = random.Random(seed)
        self.rng_r = random.Random(seed * 1009 + 17)   # 임무 거부 전용 난수열 — 본 난수열을 건드리지 않는다
        self.rng_f = random.Random(seed * 2003 + 29)   # (v0.2.3) 가상 인물 등장값 전용 난수열 — 끄면 쓰지 않아 v0.2.2 결과 그대로
        self.seed = seed
        self.month = 0
        self.ev = []
        self.k = dict(changes=[0] * 101, defect=[0] * 101, resign=[0] * 101, secede=[0] * 101, uprise=[0] * 101,
                      succession=[0] * 101, affiliated=[0] * 101, factions=[0] * 101, gold=[0] * 101, pop=[0] * 101,
                      officers=[0] * 101, free=[0] * 101, campaigns=[0] * 101, fails=[0] * 101, leader_share=[0] * 101,
                      siege_days=[], troops=[0] * 101, blockade=[0] * 101, engine_gold=[0] * 101, grain_gold=[0] * 101,
                      reward_gold=[0] * 101, loy=[0] * 101, starve=[0] * 101,
                      lowtax=[0] * 101, pol=[{}] * 101, indep=[0] * 101, vassal=[0] * 101, vassal_free=[0] * 101,
                      vassal_life=[], free_pressed=[0] * 101, annex=[0] * 101, annex_cities=[0] * 101, annex_refuse=[0] * 101,
                      annex_succ=[0] * 101, annex_follow=[0, 0], vassal_alive=[0] * 101, q65=[0] * 101, fict=[0] * 101,
                      ord_dom=[0] * 101, ref_dom=[0] * 101, ord_camp=[0] * 101, ref_camp=[0] * 101, ref_punish=[0] * 101,
                      ref_who={})
        self.build_map()
        self.offs = []
        self.live = []
        self.facs = []
        self.setup_factions()
        self.pop0 = sum(c.pop for c in self.cities)
        self.goodwill = {}
        self.ally = {}
        self.truce = {}
        self.unified = None

    # ---------- 지도 ----------
    def build_map(self):
        rng = self.rng
        W_, H_ = 10, 5
        sizes = sum(([s] * n for s, n in WM["SIZE_MIX"].items()), [])
        rng.shuffle(sizes)
        self.cities = []
        for y in range(H_):
            for x in range(W_):
                i = y * W_ + x
                s = sizes[i]
                c = City(size=s, pop=POP0[s] * rng.uniform(0.85, 1.15), gold={"SMALL": 2000, "MEDIUM": 5000, "LARGE": 12000}[s],
                         food={"SMALL": 45000, "MEDIUM": 100000, "LARGE": 220000}[s],
                         troops={"SMALL": 5000, "MEDIUM": 10000, "LARGE": 20000}[s])
                c.id = i
                c.xy = (x + rng.uniform(-0.3, 0.3), y + rng.uniform(-0.3, 0.3))
                c.owner = None
                c.nb = {}
                self.cities.append(c)
        edges = []
        for y in range(H_):
            for x in range(W_):
                i = y * W_ + x
                if x + 1 < W_:
                    edges.append((i, i + 1))
                if y + 1 < H_:
                    edges.append((i, i + W_))
                if x + 1 < W_ and y + 1 < H_ and rng.random() < 0.25:
                    edges.append((i, i + W_ + 1))
                if x > 0 and y + 1 < H_ and rng.random() < 0.25:
                    edges.append((i, i + W_ - 1))
        rng.shuffle(edges)
        keep = []
        for e in edges:
            keep.append(e)
        # 험지: 12% 간선 제거(연결 유지)
        for e in list(keep):
            if rng.random() < 0.12:
                keep.remove(e)
                if not self.connected(keep):
                    keep.append(e)
        for a, b in keep:
            d = rng.uniform(*WM["EDGE_LI"])
            self.cities[a].nb[b] = d
            self.cities[b].nb[a] = d

    def connected(self, edges):
        adj = {i: [] for i in range(len(self.cities))}
        for a, b in edges:
            adj[a].append(b)
            adj[b].append(a)
        seen = {0}
        st = [0]
        while st:
            u = st.pop()
            for v in adj[u]:
                if v not in seen:
                    seen.add(v)
                    st.append(v)
        return len(seen) == len(self.cities)

    def hops(self, src):
        d = {src: 0}
        q = [src]
        for u in q:
            for v in self.cities[u].nb:
                if v not in d:
                    d[v] = d[u] + 1
                    q.append(v)
        return d

    # ---------- 가상 인물 등장값 (v0.2.3, 11 v1.2 2.4 근사) ----------
    STATS = ("cmd", "adm", "cha", "war")

    def fict_debut(self, o):
        r = self.rng_f
        pot = {s: min(89, getattr(o, s)) for s in self.STATS}            # 본 난수열로 뽑은 값을 잠재로, FICT_CAP 89
        for s in sorted(pot, key=pot.get, reverse=True)[1:]:              # FICT_A_MAX 1: 80 이상은 하나만
            if pot[s] >= 80:
                pot[s] = max(20, min(79, r.gauss(56, 12)))
        o.pot = pot
        o.peak = r.choices((28, 32, 35), weights=(25, 50, 25))[0]        # 조숙 · 보통 · 만성
        fame_rest = o.fame - (o.cmd + o.adm + o.cha + o.war - 200) * 2
        o.age = r.randint(16, 30)
        self.fict_grow(o)
        o.fame = (o.cmd + o.adm + o.cha + o.war - 200) * 2 + fame_rest

    def fict_grow(self, o):
        for s in self.STATS:
            pv = o.pot[s]
            setattr(o, s, pv if o.age >= o.peak else max(pv - 2 * (o.peak - o.age), pv / 2))

    # ---------- 세력·장수 ----------
    def new_off(self, age=None):
        o = Off(len(self.offs), self.rng, age)
        r = self.rng_r
        o.prd = max(-1.0, min(1.0, r.gauss(0, WM["PRS_SD"])))
        o.pru = max(-1.0, min(1.0, r.gauss(0, WM["PRS_SD"])))
        self.offs.append(o)
        self.live.append(o)
        return o

    def setup_factions(self):
        rng = self.rng
        seeds = rng.sample(range(WM["N_CITY"]), WM["N_FAC"])
        for i, cid in enumerate(seeds):
            r = self.new_off(rng.randint(28, 55))
            r.amb = max(r.amb, rng.uniform(55, 90))
            f = Fac(i, r.id, cid)
            r.fac, r.city, r.rank, r.loy = i, cid, 8, 100
            self.facs.append(f)
            self.cities[cid].owner = i
        # 다중 출발 BFS 로 나머지 도시 배분
        frontier = list(seeds)
        while any(c.owner is None for c in self.cities):
            rng.shuffle(frontier)
            nxt = []
            for u in frontier:
                for v in self.cities[u].nb:
                    if self.cities[v].owner is None:
                        self.cities[v].owner = self.cities[u].owner
                        nxt.append(v)
                        break
                else:
                    continue
                nxt.append(u)
            frontier = nxt or [c.id for c in self.cities if c.owner is not None]
        n_aff = int(WM["N_OFF"] * 0.85) - WM["N_FAC"]
        own = [c.id for c in self.cities]
        for _ in range(n_aff):
            o = self.new_off()
            cid = rng.choice(own)
            o.fac, o.city = self.cities[cid].owner, cid
            o.rank = rng.choice([0, 1, 1, 2, 2, 3, 4])
            o.merit = REQ[o.rank]
            o.loy = rng.uniform(50, 80)
        for _ in range(WM["N_OFF"] - n_aff - WM["N_FAC"]):
            o = self.new_off()
            o.city = rng.randrange(WM["N_CITY"])

    def fac_cities(self, f):
        return [c for c in self.cities if c.owner == f]

    def city_offs(self, cid, fid):
        return [o for o in self.live if o.alive and o.fac == fid and o.city == cid]

    def power(self, f):
        return sum(c.troops for c in self.cities if c.owner == f) + sum(cp["att"] for cp in self.facs[f].camps)

    def rel(self, a, b, d):
        return d.get((min(a, b), max(a, b)), -1) >= self.month

    def bloc(self, a, b):
        fa, fb = self.facs[a], self.facs[b]
        return fa.lord == b or fb.lord == a or (fa.lord is not None and fa.lord == fb.lord)

    def enemy_nb(self, c):
        return [self.cities[v] for v in c.nb if self.cities[v].owner != c.owner
                and not self.rel(c.owner, self.cities[v].owner, self.ally) and not self.rel(c.owner, self.cities[v].owner, self.truce)
                and not self.bloc(c.owner, self.cities[v].owner)]

    def log(self, s):
        self.ev.append((self.month // 12, s))

    # ---------- 월 처리 ----------
    def step(self):
        m = self.month
        month = m % 12
        yr = m // 12
        if month == 0:
            self.year_start(yr)
        alive = [f for f in self.facs if f.alive]
        offs_by_city = {}
        for o in self.live:
            if o.alive and o.fac is not None:
                offs_by_city.setdefault(o.city, []).append(o)
        season = SEASON_OF_MONTH[month]
        n_cities = {f.id: 0 for f in alive}
        for c in self.cities:
            n_cities[c.owner] = n_cities.get(c.owner, 0) + 1
        top = max(n_cities.values())
        leader = max(n_cities, key=n_cities.get)
        self.k["leader_share"][yr] = max(self.k["leader_share"][yr], top / len(self.cities))
        # 경제 + 급여 + 내정
        for c in self.cities:
            f = self.facs[c.owner]
            os_ = [o for o in offs_by_city.get(c.id, []) if o.fac == c.owner]
            gov = max(os_, key=lambda o: o.adm + o.cha) if os_ else None
            war_near = bool(self.enemy_nb(c))
            c.month_start(month, gov_cha=gov.cha if gov else 0, war_near=war_near)
            sal = sum(V["PER_SALARY_RULER"] if o.id == f.ruler else salary(o.rank) for o in os_)
            pay = min(sal, max(0, c.gold))
            c.gold -= pay
            r = pay / sal if sal else 1.0
            c._pay = r
            for fc in ("MARKET", "IRRIGATION", "BARRACKS", "DRILL_GROUND"):
                if os_ and fc not in c.fac and len(c.fac) < cap(c.size, "EC_FAC_SLOTS") and c.gold > V["EC_FAC_COST"][fc] + 3 * sal:
                    c.gold -= V["EC_FAC_COST"][fc]
                    c.fac.add(fc)
                    break
            c.rich_months = c.gold / max(1, sal + c.upkeep() + c.troops * V["EC_TROOP_GOLD"])
            threat = sum(e.troops for e in self.enemy_nb(c)) * 0.5
            nd = needs(c, POL2DOM[f.policy], threat)
            # 먹일 수 없는 병력은 해산 (7장 제안 P9 — 해산병은 인구로)
            tt = c.troop_target(POL2DOM[f.policy], threat)
            if c.troops > WM["DISBAND_OVER"] * tt and c.food < WM["DISBAND_FOOD_MONTHS"] * c.troops * V["EC_FOOD_PER_TROOP"]:
                d = WM["DISBAND_RATE"] * (c.troops - WM["DISBAND_OVER"] * tt)
                c.troops -= d
                c.pop += d * V["EC_DISBAND_TO_POP"]
            count = {k: 0 for k in KINDS}
            plan = []
            for o in os_:
                best, bv = None, 0.08
                for kk in KINDS:
                    marg = (count[kk] + 1) * crowd(count[kk] + 1) - count[kk] * crowd(count[kk]) if count[kk] else 1.0
                    ms, ss = MAIN_SUB[kk]
                    v = nd[kk] * marg * (0.6 + 0.4 * ability(o.s(ms), o.s(ss)))
                    if v > bv:
                        best, bv = kk, v
                if best:
                    count[best] += 1
                    plan.append((o, best))
            budget = max(0.0, c.gold - WM["DOM_RESERVE_MONTHS"] * (sal + c.upkeep() + c.troops * V["EC_TROOP_GOLD"]))
            for o, kk in plan:
                if o.id != f.ruler and self.refuse(o, 0.0, "dom"):
                    continue
                ms, ss = MAIN_SUB[kk]
                dd = V["DOM_DAYS"][kk]
                dil = 0.55 + 0.45 * min(1, o.loy / 70)
                days = WM["WORKDAYS"] * dil
                if kk == "RELIEF":
                    if c.food < V["DOM_COST"]["RELIEF_FOOD"] * 2:
                        continue
                    c.food -= V["DOM_COST"]["RELIEF_FOOD"] * days / dd
                else:
                    cost = V["DOM_COST"].get(kk, 0) / dd * days
                    if cost > budget:
                        days *= budget / cost
                        cost = budget
                    c.gold -= cost
                    budget -= cost
                if days < 1:
                    continue
                chunks = 3
                sup0 = c.sup
                c.work(kk, ability(o.s(ms), o.s(ss)) * days / chunks, chunks, count[kk], season, gov.adm if gov else 0)
                if kk == "LEVY":
                    c.sup = max(0, c.sup - V["DOM_LEVY_SUP"] * max(0, days - chunks))
                o.merit += 25
        # 세력 안 금·군량 수송 (분기마다, 04 수송 근사: 여유 도시 → 모자란 도시, 수송 손실 WM["SHIP_LOSS"])
        if month % 3 == 0:
            for f in alive:
                own = [c for c in self.cities if c.owner == f.id]
                if len(own) < 2:
                    continue
                exp = {}
                for c in own:
                    os_ = [o for o in offs_by_city.get(c.id, []) if o.fac == c.owner]
                    exp[c.id] = c.upkeep() + c.troops * V["EC_TROOP_GOLD"] + sum(salary(o.rank) for o in os_) + 1
                for key, lo, hi, unit in (("gold", 3, 9, None), ("food", 4, 12, "food")):
                    if unit:
                        per = {c.id: max(1, c.troops * V["EC_FOOD_PER_TROOP"]) for c in own}
                    else:
                        per = exp
                    need = [(c, lo * per[c.id] - getattr(c, key)) for c in own if getattr(c, key) < lo * per[c.id]]
                    give = [(c, getattr(c, key) - hi * per[c.id]) for c in own if getattr(c, key) > hi * per[c.id]]
                    pool = sum(g for _, g in give)
                    want = sum(n for _, n in need)
                    if pool <= 0 or want <= 0:
                        continue
                    r = min(1.0, want / pool)
                    for c, g in give:
                        setattr(c, key, getattr(c, key) - g * r)
                    got = min(pool, want) * (1 - WM["SHIP_LOSS"])
                    for c, n in need:
                        setattr(c, key, getattr(c, key) + got * n / want)
        # 공물 (04 6.3 DIP_VASSAL_TRIBUTE): 종속국 도시 세수의 15% 를 종주 수도로
        for c in self.cities:
            lf = self.facs[c.owner].lord
            if lf is not None and self.facs[lf].alive:
                t = min(max(0, c.gold), V["DIP_VASSAL_TRIBUTE"] * gold_income(c))
                c.gold -= t
                self.cities[self.facs[lf].capital].gold += t
        # 태수 세율 규칙 (7장 제안 P8 AI_TAX_BAND): 금고가 지출 N개월분을 넘으면 감세, 모자라면 증세
        for c in self.cities:
            os_ = [o for o in offs_by_city.get(c.id, []) if o.fac == c.owner]
            exp = c.upkeep() + c.troops * V["EC_TROOP_GOLD"] + sum(salary(o.rank) for o in os_) + 1
            mo = c.gold / exp
            band = V["AI_TAX_BAND"]
            if mo > band["LOW_ABOVE"]:
                c.tax = "LOW"
            elif mo < band["HIGH_BELOW"] and c.sup > band["HIGH_MIN_SUP"]:
                c.tax = "HIGH"
            elif band["NORMAL_FROM"] <= mo <= band["NORMAL_TO"]:
                c.tax = "NORMAL"
        # 곡물 매입 · 포상 (금 싱크, 04 4.2 GRAIN_TRADE · 5.5 하사)
        price = V["EC_FOOD_PRICE"][season]
        for c in self.cities:
            os_ = [o for o in offs_by_city.get(c.id, []) if o.fac == c.owner]
            exp = c.upkeep() + c.troops * V["EC_TROOP_GOLD"] + sum(salary(o.rank) for o in os_)
            reserve = WM["RESERVE_MONTHS"] * exp
            if "MARKET" in c.fac and c.gold > reserve:
                adm = max((o.adm for o in os_), default=40)
                pr = price * (1 + V["EC_TRADE_SPREAD"] * (1 - V["EC_TRADE_ADMIN"] * adm / 100))
                want = WM["STOCK_MONTHS"] * c.troops * V["EC_FOOD_PER_TROOP"] - c.food
                amt = max(0, min(want, V["EC_TRADE_CAP"] * c.comm, (c.gold - reserve) / pr))
                c.food += amt
                c.gold -= amt * pr
                self.k["grain_gold"][yr] += amt * pr
            if c.gold > 2 * reserve:
                for o in sorted(os_, key=lambda o: o.loy)[:2]:
                    if o.loy < 60 and o.id != self.facs[c.owner].ruler:
                        g = salary(o.rank) * 2
                        c.gold -= g
                        o.loy = min(100, o.loy + V["W_L_INST"]["REWARD"])
                        self.k["reward_gold"][yr] += g
        # 장수: 충성 · 이탈 · 승진
        self.officers_month(n_cities, leader, top)
        # 거병
        self.uprisings()
        # 세력 판단 · 원정
        for f in [f for f in self.facs if f.alive]:
            for cp in [x for x in f.camps if x["end"] <= m]:
                f.camps.remove(cp)
                self.resolve(f, cp)
        for f in [f for f in self.facs if f.alive]:
            corps = min(V["PER_CORPS_MAX"]["MAX"], n_cities.get(f.id, 0) // V["PER_CORPS_MAX"]["CITIES_PER_CORPS"])
            if len(f.camps) < 1 + corps:   # 동시 원정 = 군주 직할 1 + 군단 수 (04 5.8 PER_CORPS_MAX)
                self.consider_campaign(f, leader, top)
        self.check_dead()
        self.month += 1

    def officers_month(self, n_cities, leader, top):
        rng = self.rng
        yr = self.month // 12
        hop_cache = {}
        rank_cnt = {}
        pw_cache = {}
        for o in self.live:
            if o.alive and o.fac is not None:
                rank_cnt[(o.fac, o.rank)] = rank_cnt.get((o.fac, o.rank), 0) + 1
        for o in self.live:
            if not o.alive:
                continue
            if o.fac is None:
                # 재야: 임관 (02 lord_score 근사 — 이웃 세력 중 가장 큰 세력 선호)
                c = self.cities[o.city]
                if rng.random() < WM["ENLIST_P"] * (1.2 - o.amb / 250):
                    cands = [c.owner] + [self.cities[v].owner for v in c.nb]
                    fid = max(cands, key=lambda f: n_cities.get(f, 0) + rng.uniform(0, 3))
                    tgt = [x for x in self.fac_cities(fid)]
                    if tgt:
                        o.fac = fid
                        o.city = min(tgt, key=lambda x: len(self.city_offs(x.id, fid))).id
                        o.rank, o.loy, o.joined = 0, 62, self.month
                elif rng.random() < 0.05:
                    o.city = rng.choice(list(c.nb))
                continue
            f = self.facs[o.fac]
            if o.id == f.ruler:
                continue
            cap_id = f.capital
            if cap_id not in hop_cache:
                hop_cache[cap_id] = self.hops(cap_id)
            far = min(1.0, hop_cache[cap_id].get(o.city, 9) / 6)
            c = self.cities[o.city]
            pay = getattr(c, "_pay", 1.0)
            fc = n_cities.get(o.fac, 0)
            enemy = sum(e.troops for e in self.enemy_nb(c))
            if o.fac not in pw_cache:
                pw_cache[o.fac] = self.power(o.fac)
            mine = pw_cache[o.fac] if fc <= 3 else c.troops * 3
            doom = min(1.0, enemy / max(1, mine + enemy))
            ruler = self.offs[f.ruler]
            match = 1 - abs(ruler.amb - o.amb) / 100 * 0.5 - abs(ruler.fid - o.fid) / 100 * 0.5
            rank_gap = max(0, (o.merit - REQ[o.rank + 1]) / 1000) if o.rank < 8 else 0
            target = (52 + V["W_L_INST"]["PAY"] * (pay - 1) + 2.0 * o.rank + 15 * (o.fid - 50) / 50
                      - V["W_L_INST"]["FAR"] * far * (1 + o.amb / 100) + 15 * (match - 0.75)
                      + WM["LOY_PROS"] * min(1, fc / 12) - 15 * doom - 15 * min(1, rank_gap)
                      + (8 if self.month - o.joined < 24 else 0))
            o.loy += WM["LOY_DRIFT"] * (target - o.loy) + rng.gauss(0, 2)
            o.loy = max(0, min(100, o.loy))
            # 승진 (공적 → 관직, 자리 여유는 세력 도시 수 비례로 근사)
            if (o.rank < 7 and o.merit >= REQ[o.rank + 1] and rng.random() < 0.3
                    and rank_cnt.get((o.fac, o.rank + 1), 0) < quota(o.rank + 1, fc)):
                rank_cnt[(o.fac, o.rank + 1)] = rank_cnt.get((o.fac, o.rank + 1), 0) + 1
                o.rank += 1
                o.loy = min(100, o.loy + V["W_L_INST"]["RANKUP"])
            # 이탈 사다리 (02 10.3 W_DP·DP_T)
            alt = 0.2 + 0.4 * min(1, len([v for v in c.nb if self.cities[v].owner != o.fac]) / 2)
            if o.amb >= V["GATE_AMB_SECEDE"] and fc >= 3 and o.city != f.capital:
                alt = max(alt, far * o.amb / 100 + 0.3)   # 멀리 떨어진 야심가 태수에게는 '자립' 이 대안 (02 10.4 secede)
            w = V["W_DP"]
            dp = (w["LOY"] * (1 - o.loy / 100) + w["ALT"] * alt + w["DANGER"] * doom
                  - w["FID"] * (o.fid / 100) - w["BOND"] * 0.4 + 0.05 + o.dpx)
            o.dp = dp
            stage = sum(1 for t in V["DP_T"].values() if dp >= t)
            ap = WM["ACT_P"]
            is_gov = o is max(self.city_offs(o.city, o.fac), key=lambda x: x.adm + x.cha) if stage >= 5 else False
            if (stage >= 5 and is_gov and o.amb >= V["GATE_AMB_SECEDE"] and fc >= 3 and o.city != f.capital
                    and rng.random() < ap["SECEDE"]):
                self.secede(o, f)
            elif stage >= 4 and o.fid < V["GATE_FID_ABSCOND"] and rng.random() < ap["DEFECT"]:
                others = [self.cities[v].owner for v in c.nb if self.cities[v].owner != o.fac]
                if others:
                    nf = rng.choice(others)
                    tgt = self.fac_cities(nf)
                    o.fac, o.city, o.rank, o.loy, o.joined = nf, rng.choice(tgt).id, max(0, o.rank - 1), 60, self.month
                    self.k["defect"][yr] += 1
            elif stage >= 3 and rng.random() < ap["RESIGN"]:
                o.fac, o.rank = None, 0
                self.k["resign"][yr] += 1

    def refuse(self, o, risk, kind):
        """02 10.1 임무 거부 판정 (월 단위 근사). U_acc = W_ORDER·C·imp, U_ref = D − PUN·est·(1+신중⁺) + SLIGHT·gap⁺·자존⁺ + DANGER·Risk·RA·(1−의리⁺)"""
        if not WM["REFUSE_ON"]:
            return False
        r = self.rng_r
        yr = self.month // 12
        amb, fid = (o.amb - 50) / 50, (o.fid - 50) / 50
        w0, w = V["W_C0"], V["W_C"]
        C0 = w0["FID"] * fid + w0["PRU"] * o.pru - w0["AMB"] * amb - w0["PRD"] * o.prd
        C = max(-1.0, min(1.0, C0 + w["LOY"] * o.loy / 100 + (w["TRU"] + w["AFF"]) * WM["REF_REL"] + w["AUTH"] * 0.8))
        gap = min(1.0, max(0.0, (o.merit - REQ[o.rank + 1]) / 1000)) if o.rank < 8 else 0.0
        ra = max(V["RA_MIN"], min(V["RA_MAX"], V["RA_BASE"] + V["W_RA_PRU"] * o.pru))
        d = r.gauss(*WM["REF_D"])
        u_acc = V["W_ORDER"] * C * WM["REF_IMP"] - V["W_RISK"] * risk * ra
        u_ref = (d - V["W_REF_PUN"] * WM["REF_EST"] * (1 + max(0.0, o.pru)) + V["W_REF_SLIGHT"] * gap * max(0.0, o.prd)
                 + V["W_REF_DANGER"] * risk * ra * (1 - max(0.0, fid)))
        k = "camp" if kind == "camp" else "dom"
        self.k["ord_" + k][yr] += 1
        if u_ref <= u_acc:
            return False
        self.k["ref_" + k][yr] += 1
        self.k["ref_who"][o.id] = self.k["ref_who"].get(o.id, 0) + 1
        if r.random() < WM["REFUSE_PUNISH_P"]:
            o.loy = max(0, o.loy - V["W_L_INST"]["PUNISH"])
            self.k["ref_punish"][yr] += 1
        return True

    def secede(self, o, f):
        c = self.cities[o.city]
        nf = Fac(len(self.facs), o.id, c.id, "SECEDE")
        nf.founded = self.month
        self.facs.append(nf)
        c.owner = nf.id
        for x in self.city_offs(c.id, f.id):
            if x is o or self.rng.random() < 1 - x.loy / 100:
                x.fac, x.loy = nf.id, 65
            else:
                tgt = self.fac_cities(f.id)
                x.city = self.rng.choice(tgt).id if tgt else x.city
        o.fac, o.rank, o.loy = nf.id, 8, 100
        self.k["secede"][self.month // 12] += 1
        self.k["changes"][self.month // 12] += 1
        self.log(f"독립: 장수 {o.id} 가 도시 {c.id} 를 들고 세력 {f.id} 에서 독립")

    def uprisings(self):
        rng = self.rng
        for c in self.cities:
            if c.order < WM["UPRISE_ORDER"] and c.sup < WM["UPRISE_SUP"] and rng.random() < WM["UPRISE_P"]:
                lead = [o for o in self.live if o.alive and o.fac is None and o.city == c.id and o.amb >= V["GATE_AMB_REBEL"]]
                o = lead[0] if lead else self.new_off(rng.randint(25, 45))
                o.city = c.id
                o.amb = max(o.amb, 70)
                rebels = min(V["PER_UPRISE_TROOPS"]["MAX"], 2000 + 0.03 * c.pop)
                if rebels > c.troops * 0.6:
                    old = c.owner
                    nf = Fac(len(self.facs), o.id, c.id, "UPRISING")
                    nf.founded = self.month
                    self.facs.append(nf)
                    for x in self.city_offs(c.id, old):
                        tgt = [y for y in self.fac_cities(old) if y.id != c.id]
                        if tgt:
                            x.city = rng.choice(tgt).id
                        else:
                            x.fac = None
                    c.owner = nf.id
                    c.troops = rebels
                    c.order = 50
                    o.fac, o.city, o.rank, o.loy = nf.id, c.id, 8, 100
                    self.k["uprise"][self.month // 12] += 1
                    self.k["changes"][self.month // 12] += 1
                    self.log(f"거병: 도시 {c.id} 에서 세력 {old} 에 반기")
                else:
                    c.troops -= rebels * 0.5
                    c.order = min(100, c.order + 10)

    # ---------- 원정 ----------
    def p_fall(self, att, deff, c, att_cmd=60, def_cmd=60, tr_a=50, tr_d=50, eng=True):
        th = (WM["SIEGE_RATIO"][0] + WM["SIEGE_RATIO"][1] * c.wall / max(1, c.wall_max)) * (1.0 if eng else WM["NO_ENGINE"])
        x = (WM["SIEGE_SLOPE"] * (math.log(max(1, att) / max(1, deff)) - math.log(th))
             + 0.074 * (att_cmd - def_cmd) + 4.17 * math.log(max(10, tr_a) / max(10, tr_d)) * 0.5)
        return logistic(x)

    def defense(self, c):
        d = c.troops
        for v in c.nb:
            n = self.cities[v]
            if n.owner == c.owner:
                d += WM["REINF"] * max(0, n.troops - V["DOM_TROOP_FLOOR"][n.size])
            elif self.rel(n.owner, c.owner, self.ally):
                d += WM["ALLY_REINF"] * max(0, n.troops - V["DOM_TROOP_FLOOR"][n.size])
        return d

    def muster(self, f, dst):
        """dst 를 치려고 2칸 안 자기 도시에서 모을 수 있는 병력 [(도시, 수)] (02 9.3 군단 편성 근사)"""
        hop = self.hops(dst.id)
        out = []
        for c in self.cities:
            if c.owner != f.id or hop.get(c.id, 9) > 2:
                continue
            front = bool(self.enemy_nb(c))
            keep = max(V["DOM_TROOP_FLOOR"][c.size], (WM["GARRISON_KEEP"] if front else WM["INNER_KEEP"]) * c.troops)
            n = max(0, c.troops - keep)
            if n >= 1000:
                out.append((c, n))
        return out

    def consider_campaign(self, f, leader, top):
        rng = self.rng
        m = self.month
        if f.policy != "EXPAND" and m % 3 != f.id % 3:
            return
        own = self.fac_cities(f.id)
        best = None
        tp = V["T_CAMPAIGN_PWIN"][f.policy]
        seen = set()
        for src0 in own:
            for dst in self.enemy_nb(src0):
                if dst.id in seen or any(x["dst"] == dst.id for x in f.camps):
                    continue
                seen.add(dst.id)
                ms = self.muster(f, dst)
                adj = [c for c, n in ms if dst.id in c.nb]
                if not adj:
                    continue
                src = max(adj, key=lambda c: c.troops)
                att = sum(n for c, n in ms)
                if att < 5000:
                    continue
                gold = sum(c.gold for c, n in ms)
                eng_cost = att * WM["ENGINE_SHARE"] / 1000 * WM["ENGINE_PRICE"]
                eng = gold >= eng_cost + 3000
                deff = self.defense(dst)
                cmd_a = max((o.cmd for o in self.city_offs(src.id, f.id)), default=40)
                cmd_d = max((o.cmd for o in self.city_offs(dst.id, dst.owner)), default=40)
                p = self.p_fall(att, deff, dst, cmd_a, cmd_d, src.training, dst.training, eng)
                march = 2 * src.nb[dst.id] / (V["MV_BASE_SPEED"]["UNIT_INFANTRY"] * size_mult(att))
                days = march + rng.uniform(*WM["SIEGE_DAYS"])
                plan = "ASSAULT"
                fd = dst.food / max(1, dst.troops * V["EC_FOOD_PER_TROOP"] * V["EC_SIEGE_FOOD_MULT"] / 30)
                if fd <= WM["BLOCKADE_DAYS"] and att >= WM["BLOCKADE_RATIO"] * deff and WM["BLOCKADE_P"] > p:
                    p, plan, days = WM["BLOCKADE_P"], "BLOCKADE", march + fd + 10
                if p < tp:
                    continue
                food = att * days / 30 * V["UNIT_FOOD"]["SIEGE_ATTACK"]
                if sum(c.food - 3 * c.troops for c, n in ms) < food:
                    continue
                wt = V["W_T"]
                val = (dst.pop / cap("LARGE", "EC_POP_CAP") + dst.comm / 1000 + dst.agri / 1000) / 3
                score = wt["VAL"] * val + p + (wt["DIP"] * 0.3 if dst.owner == leader and top / len(self.cities) > WM["LEADER_SHARE"] else 0)
                if best is None or score > best[0]:
                    best = (score, src, dst, att, ms, p, days, food, eng, eng_cost, plan)
        if not best:
            return
        _, src, dst, att, ms, p, days, food, eng, eng_cost, plan = best
        if WM["REFUSE_ON"]:
            cands = sorted((o for o in self.city_offs(src.id, f.id) if o.id != f.ruler), key=lambda o: -o.cmd)[:WM["CAMP_ASK"]]
            cmd0 = cands[0].cmd if cands else 40
            got = next((o for o in cands if not self.refuse(o, WM["CAMP_RISK"], "camp")), None)
            cmd1 = got.cmd if got else 40
            if cmd1 != cmd0:   # 지휘관이 바뀐 만큼 함락 확률을 다시 본다 (11 통솔 차 0.074/점)
                cmd_d = max((o.cmd for o in self.city_offs(dst.id, dst.owner)), default=40)
                deff = self.defense(dst)
                if plan == "ASSAULT":
                    p = self.p_fall(att, deff, dst, cmd1, cmd_d, src.training, dst.training, eng)
        tf = sum(max(1, c.food) for c, n in ms)
        tg = sum(max(1, c.gold) for c, n in ms)
        for c, n in ms:
            c.troops -= n
            c.food -= food * max(1, c.food) / tf
            if eng:
                c.gold -= eng_cost * max(1, c.gold) / tg
        self.k["engine_gold"][m // 12] += eng_cost if eng else 0
        fd = dst.food / max(1, dst.troops * V["EC_FOOD_PER_TROOP"] * V["EC_SIEGE_FOOD_MULT"] / 30)
        self.k["siege_days"].append(fd)
        self.k["blockade"][m // 12] += plan == "BLOCKADE"
        f.camps.append(dict(src=src.id, dst=dst.id, att=att, parts=[(c.id, n) for c, n in ms], p=p, eng=eng, plan=plan,
                          end=m + max(1, round(days / 30)), owner=dst.owner))
        self.k["campaigns"][m // 12] += 1

    def give_back(self, f, cp, ratio):
        for cid, n in cp["parts"]:
            c = self.cities[cid]
            if c.owner == f.id:
                c.troops += n * ratio

    def resolve(self, f, cp):
        rng = self.rng
        src, dst = self.cities[cp["src"]], self.cities[cp["dst"]]
        yr = self.month // 12
        if dst.owner == f.id or src.owner != f.id:
            self.give_back(f, cp, 1.0)
            return
        deff = self.defense(dst)
        cmd_a = max((o.cmd for o in self.city_offs(src.id, f.id)), default=40)
        cmd_d = max((o.cmd for o in self.city_offs(dst.id, dst.owner)), default=40)
        p = self.p_fall(cp["att"], deff, dst, cmd_a, cmd_d, src.training, dst.training, cp["eng"])
        L = dict(WM["LOSS"])
        if cp["plan"] == "BLOCKADE":
            p = WM["BLOCKADE_P"] if cp["att"] >= WM["BLOCKADE_RATIO"] * deff else p
            L["ATT_WIN"], L["DEF_FALL"] = WM["BLOCKADE_LOSS"], 0.0
        if rng.random() < p:
            old = dst.owner
            surv = cp["att"] * (1 - L["ATT_WIN"])
            for v in dst.nb:
                n = self.cities[v]
                if n.owner == f.id and n is not src:
                    pass
            dst.gold *= (1 - V["EC_FALL_RES"]["DESTROY"] - V["EC_FALL_RES"]["LOOT"])
            src.gold += 0  # 노획은 원정군 귀속(근사: 함락 도시에 남김)
            dst.food *= (1 - V["EC_FALL_RES"]["DESTROY"])
            dst.sup *= V["EC_FALL_SUP_MULT"]
            dst.order *= V["EC_FALL_ORDER_MULT"]
            for fc in sorted(dst.fac):
                if rng.random() < V["EC_FALL_FAC_P"]:
                    dst.fac.discard(fc)
            rem = dst.troops * (1 - L["DEF_FALL"])
            dst.troops = surv * 0.5 + rem * WM["SURRENDER_ABSORB"]
            dst.pop += rem * (1 - WM["SURRENDER_ABSORB"]) * V["EC_DISBAND_TO_POP"]
            self.give_back(f, cp, 0.5 * (1 - L["ATT_WIN"]))
            dst.wall = dst.wall_max * 0.5
            for o in self.city_offs(dst.id, old):
                r = rng.random()
                tgt = [x for x in self.fac_cities(old) if x.id != dst.id]
                if o.id == self.facs[old].ruler:
                    if tgt:
                        self.facs[old].capital = tgt[0].id
                        o.city = tgt[0].id
                    else:
                        o.alive = rng.random() > 0.5
                        o.fac = None
                    continue
                if r < WM["CAPTURE"]["FLEE"] and tgt:
                    o.city = rng.choice(tgt).id
                elif r < WM["CAPTURE"]["FLEE"] + WM["CAPTURE"]["EXEC"]:
                    o.alive = False
                elif rng.random() < 1 - o.loy / 100 + 0.2:
                    o.fac, o.city, o.loy, o.rank, o.joined = f.id, dst.id, 55, max(0, o.rank - 1), self.month
                else:
                    o.fac, o.rank = None, 0
            dst.owner = f.id
            self.facs[old].losses_year += 1
            if self.facs[old].capital == dst.id:
                rest = self.fac_cities(old)
                if rest:
                    self.facs[old].capital = rest[0].id
            # 원정군 장수 일부가 새 도시로
            mv = self.city_offs(src.id, f.id)
            for o in mv[: max(1, len(mv) // 3)]:
                if o.id != f.ruler:
                    o.city = dst.id
            self.k["changes"][yr] += 1
        else:
            self.give_back(f, cp, 1 - L["ATT_FAIL"])
            dst.troops *= (1 - L["DEF_WIN"])
            self.k["fails"][yr] += 1
            if rng.random() < WM["TRUCE_AFTER_FAIL"]:
                a, b = min(f.id, dst.owner), max(f.id, dst.owner)
                self.truce[(a, b)] = self.month + V["DIP_TRUCE_MAX"] // 30

    def check_dead(self):
        for f in self.facs:
            if f.alive and not any(c.owner == f.id for c in self.cities):
                f.alive = False
                for o in self.live:
                    if o.alive and o.fac == f.id:
                        o.fac, o.rank = None, 0
                self.log(f"멸망: 세력 {f.id}")

    # ---------- 연초 ----------
    def year_start(self, yr):
        rng = self.rng
        for o in self.live:
            if not o.alive:
                continue
            o.age += 1
            if o.pot is not None:
                self.fict_grow(o)
            if o.age >= o.life:
                o.alive = False
                if o.fac is not None and self.facs[o.fac].ruler == o.id:
                    self.succession(self.facs[o.fac])
        self.live = [o for o in self.live if o.alive]
        active = len(self.live)
        sp = V["FICT_SPAWN"]
        n = min(sp["MAX_PER_YEAR"], max(0, round((sp["TARGET_ACTIVE"] - active) / sp["FILL_YEARS"])))
        for _ in range(n):
            o = self.new_off(rng.randint(18, 22))
            o.city = rng.randrange(len(self.cities))
            if WM["FICT_DEBUT"] == "11":
                self.fict_debut(o)
        # 방침 (02 9.2 근사)
        tot = sum(c.troops for c in self.cities)
        for f in self.facs:
            if not f.alive:
                continue
            own = self.fac_cities(f.id)
            mine = sum(c.troops for c in own)
            enemies = {c2.owner for c in own for c2 in self.enemy_nb(c)}
            epow = sum(self.power(e) for e in enemies)
            doom = min(1.5, epow / max(1, mine) * V["W_DOOM"]["POW"] + V["W_DOOM"]["LOSS"] * f.losses_year)
            food_m = sum(c.food for c in own) / max(1, sum(c.troops for c in own))
            r = self.offs[f.ruler]
            u = {
                "EXPAND": 0.6 * r.amb / 100 + 0.6 * (1 - min(1, doom)) + 0.4 * min(1, food_m / 12) + 0.2,
                "CONSOLIDATE": 1.0 * (1 - min(1, food_m / 6)) + 0.8 * min(1, f.losses_year / 2) + 0.3,
                "DEFEND": 1.2 * min(1, doom) - 0.2,
                "DIPLOMACY": 0.6 * min(1, len(enemies) / 3) + 0.2,
                "TALENT": 1.0 * max(0, 1 - len([o for o in self.live if o.alive and o.fac == f.id]) / (WM["PER_CITY_OFF"] * max(1, len(own)))) + 0.1,
            }
            u[f.policy] += V["POLICY_INERTIA"]
            for kk in u:
                u[kk] += rng.gauss(0, 0.1)
            f.policy = max(u, key=u.get)
            f.losses_year = 0
            # 후방 → 전방 병력 이동
            border = [c for c in own if self.enemy_nb(c)]
            inner = [c for c in own if not self.enemy_nb(c)]
            if border and inner:
                for c in inner:
                    mv = WM["MOVE_TROOPS"] * max(0, c.troops - V["DOM_TROOP_FLOOR"][c.size])
                    c.troops -= mv
                    b = max(border, key=lambda x: sum(e.troops for e in self.enemy_nb(x)) - x.troops)
                    b.troops += mv
                    fm = min(max(0, c.food - 6 * c.troops), 12 * mv)
                    c.food -= fm
                    b.food += fm
            # 장수 재배치: 도시 세수 몫에 비례 (최소 1명, 02 9.4 인사 근사)
            offs = [o for o in self.live if o.alive and o.fac == f.id and o.id != f.ruler]
            inc = {c.id: max(1.0, gold_income(c)) for c in own}
            tot_inc = sum(inc.values())
            want = {cid: max(1, round(len(offs) * x / tot_inc)) for cid, x in inc.items()}
            cnt = {c.id: [] for c in own}
            for o in offs:
                if o.city not in cnt:
                    o.city = own[0].id
                cnt[o.city].append(o)
            spare = []
            for cid, lst in cnt.items():
                lst.sort(key=lambda o: o.adm + o.cha)
                while len(lst) > want[cid]:
                    spare.append(lst.pop(0))
            for cid in sorted(cnt, key=lambda x: len(cnt[x]) - want[x]):
                while spare and len(cnt[cid]) < want[cid]:
                    o = spare.pop()
                    o.city = cid
                    cnt[cid].append(o)
            for o in spare:
                cid = max(cnt, key=lambda x: inc[x] / (1 + len(cnt[x])))
                o.city = cid
                cnt[cid].append(o)
        # 복속 (04 6.3 VASSALAGE 근사): 약소 세력이 이웃 강국에 복속, 종주가 약해지면 독립 선언
        pw = {f.id: self.power(f.id) for f in self.facs if f.alive}
        nc = {f.id: len(self.fac_cities(f.id)) for f in self.facs if f.alive}
        annexing = set()                             # 04 6.9 "동시 진행": 종주는 한 해에 병합 담판 하나
        for f in list(self.facs):
            if not f.alive:
                continue
            if f.lord is not None:
                lf = self.facs[f.lord]
                pressed = f.pressure_until > self.month
                if (not lf.alive or pw.get(lf.id, 0) < V["T_VASSAL_FREE_RATIO"] * pw[f.id]
                        or (lf.ruler != f.lord_ruler and rng.random() < WM["VASSAL_FREE_ON_SUCC"])
                        or (pressed and rng.random() < WM["ANNEX_PRESSURE_FREE_P"])):
                    self.log(f"복속 해제: 세력 {f.id} 가 세력 {f.lord} 에서 독립")
                    self.k["vassal_life"].append((self.month - f.vassal_month) / 12)
                    f.lord = None
                    f.free_year = yr
                    self.k["vassal_free"][yr] += 1
                    self.k["free_pressed"][yr] += pressed
                    continue
                if WM["ANNEX_ON"]:
                    self.consider_annex(f, lf, pw, nc, annexing)
                continue
            if (yr < 1 or yr - getattr(f, "free_year", -99) < WM["VASSAL_COOLDOWN"] or nc[f.id] > WM["VASSAL_MAX_CITIES"]
                    or any(x.lord == f.id for x in self.facs if x.alive)):
                continue
            nbf = {self.cities[v].owner for c in self.fac_cities(f.id) for v in c.nb} - {f.id}
            nbf = [x for x in nbf if self.facs[x].lord is None and nc[x] / len(self.cities) <= WM["VASSAL_LEADER_CAP"]]
            if not nbf:
                continue
            big = max(nbf, key=lambda x: pw[x])
            ratio = pw[big] / max(1, pw[f.id])
            r = self.offs[f.ruler]
            if ratio >= WM["VASSAL_RATIO"] and rng.random() < WM["VASSAL_P"] * (1.5 - r.amb / 100):
                f.lord = big
                f.lord_ruler = self.facs[big].ruler
                f.vassal_month = self.month
                for cp in list(self.facs[big].camps):
                    if self.cities[cp["dst"]].owner == f.id:
                        self.facs[big].camps.remove(cp)
                        self.give_back(self.facs[big], cp, 1.0)
                self.k["vassal"][yr] += 1
                self.log(f"복속: 세력 {f.id} 가 세력 {big} 에 복속")
        # 외교: 공동 위협 → 동맹 (04 6.5 common_threat 근사)
        alive = [f.id for f in self.facs if f.alive]
        ncity = {fid: len(self.fac_cities(fid)) for fid in alive}
        adj = {fid: set() for fid in alive}
        for c in self.cities:
            for v in c.nb:
                o2 = self.cities[v].owner
                if o2 != c.owner:
                    adj[c.owner].add(o2)
        for a in alive:
            for b in adj[a]:
                if a < b and not self.rel(a, b, self.ally):
                    thirds = (adj[a] & adj[b]) - {a, b}
                    th = max((self.power(t) for t in thirds), default=0) / max(1, min(self.power(a), self.power(b)))
                    p = WM["ALLY_BASE"] + WM["ALLY_THREAT"] * max(0, th - 1)
                    if any(ncity[t] / len(self.cities) > WM["LEADER_SHARE"] for t in thirds):
                        p += 0.3
                    if rng.random() < min(0.8, p):
                        self.ally[(a, b)] = self.month + V["DIP_ALLIANCE_MAX"] // 30
        # 연간 지표
        self.record(yr)

    def succession(self, f):
        rng = self.rng
        cands = [o for o in self.live if o.alive and o.fac == f.id and o.id != f.ruler]
        self.k["succession"][self.month // 12] += 1
        f.succ_month = self.month
        if not cands:
            for c in self.cities:
                if c.owner == f.id:
                    pass
            heir = self.new_off(rng.randint(18, 30))
            heir.fac, heir.city = f.id, f.capital
            cands = [heir]
        heir = max(cands, key=lambda o: o.merit + o.cha * 5 + rng.uniform(0, 300))
        f.ruler = heir.id
        heir.rank, heir.loy = 8, 100
        heir.city = f.capital
        for o in cands:
            if o is not heir:
                o.loy += WM["NEW_RULER_LOY"] + 8 * (heir.cha - 56) / 20
                o.joined = min(o.joined, self.month - 24)

    def consider_annex(self, f, lf, pw, nc, annexing):
        """04 6.9 종속국 평화 병합 근사 (연 1회 판정)"""
        rng = self.rng
        yr = self.month // 12
        if lf.id in annexing or self.month - f.vassal_month < V["DIP_ANNEX_MIN_DAYS"] / 30:
            return
        if nc.get(lf.id, 0) / WM["N_CITY"] > V["DIP_ANNEX_LORD_SHARE_MAX"]:   # 12 제안 P13 (세력 균형)
            return
        ratio = pw[lf.id] / max(1, pw[f.id])
        if ratio < V["DIP_ANNEX_POWER_RATIO"]:
            return
        succ = self.month - f.succ_month <= V["DIP_ANNEX_SUCC_DAYS"] / 30
        # 종주 순수지 (04 6.9 · 02 9.2.1): 병합 뒤 직접 세수 − 지금 공물 − 늘어나는 급여·유지비, DIP_ANNEX_HORIZON 개월 합
        own = self.fac_cities(f.id)
        offs = [o for o in self.live if o.alive and o.fac == f.id]
        net = V["DIP_ANNEX_HORIZON"] * (sum(gold_income(c) * (1 - V["DIP_VASSAL_TRIBUTE"]) - c.upkeep() - c.troops * V["EC_TROOP_GOLD"] for c in own)
                                        - sum(salary(min(o.rank, V["PER_ANNEX_RANK_CAP"])) for o in offs if o.id != f.ruler)
                                        - salary(WM["ANNEX_RULER_RANK"]))
        if net < 0 and not succ:
            return
        if rng.random() >= (1.0 if succ else WM["ANNEX_PROPOSE_P"]):
            return
        annexing.add(lf.id)
        a = WM["ANNEX_ACC"]
        r = self.offs[f.ruler]
        if WM["ANNEX_PRIDE_FORM"] == "11":   # 11 v1.2 11.3: 자존 0~100 = 50 + 50·p̂_pride
            pride = a["PRIDE"] * (0.6 * r.amb + 0.4 * (50 + 50 * r.prd)) / 100
        else:
            pride = a["PRIDE"] * (r.amb - 50) / 50
        p = (a["POST"] + a["POWER"] * math.log(ratio / V["DIP_ANNEX_POWER_RATIO"]) - pride
             - a["CITY"] * (nc[f.id] - 1) + (a["SUCC"] if succ else 0))
        if WM["ANNEX_ACC_FORM"] == "sigma":   # 11 v1.2 13.3 D12: 효용 단위 → 02 6.4 2지선다 p_react
            d = p - WM["ANNEX_ACC_BASE"]
            tau = max(0.08, 0.25 * (1 - 0.5 * r.pru))
            pa = 1.0 if d >= 0.5 else 0.0 if d <= -0.5 else 1 / (1 + math.exp(-d / tau))
        else:
            pa = max(0.02, min(0.95, p))
        if rng.random() >= pa:
            f.pressure_until = self.month + V["DIP_ANNEX_PRESSURE_DAYS"] / 30
            self.k["annex_refuse"][yr] += 1
            return
        for cp in list(f.camps):
            f.camps.remove(cp)
            self.give_back(f, cp, 1.0)
        for c in own:
            c.owner = lf.id
        for o in offs:
            if o.id == f.ruler:
                o.fac, o.rank, o.loy, o.joined = lf.id, WM["ANNEX_RULER_RANK"], 60, self.month
                continue
            fo = WM["ANNEX_FOLLOW"]
            if rng.random() < fo["BASE"] + fo["LOY"] * o.loy / 100:
                o.fac, o.rank, o.loy, o.joined = lf.id, min(o.rank, V["PER_ANNEX_RANK_CAP"]), 55, self.month
                self.k["annex_follow"][0] += 1
            else:
                o.fac, o.rank = None, 0
                self.k["annex_follow"][1] += 1
        f.alive = False
        f.lord = None
        self.k["vassal_life"].append((self.month - f.vassal_month) / 12)
        self.k["annex"][yr] += 1
        self.k["annex_cities"][yr] += len(own)
        self.k["changes"][yr] += len(own)   # 병합도 도시 주인이 바뀐 것(G6·G7)
        self.k["annex_succ"][yr] += succ
        self.log(f"병합: 세력 {f.id} 가 종주 {lf.id} 에 병합 (도시 {len(own)})")

    def record(self, yr):
        k = self.k
        alive = [f for f in self.facs if f.alive]
        k["factions"][yr] = len(alive)
        k["vassal_alive"][yr] = sum(1 for f in alive if f.lord is not None)
        k["indep"][yr] = sum(1 for f in alive if f.lord is None)
        k["gold"][yr] = sum(c.gold for c in self.cities) / len(self.cities)
        k["pop"][yr] = sum(c.pop for c in self.cities) / self.pop0
        lv = [o for o in self.live if o.alive]
        k["q65"][yr] = sum(1 for o in lv if max(o.cmd, o.adm, o.cha, o.war) >= 65) / max(1, len(lv))
        k["fict"][yr] = sum(1 for o in lv if o.pot is not None) / max(1, len(lv))
        k["troops"][yr] = sum(c.troops for c in self.cities)
        k["starve"][yr] = sum(1 for c in self.cities if c.food < c.troops * V["EC_FOOD_PER_TROOP"]) / len(self.cities)
        k["lowtax"][yr] = sum(1 for c in self.cities if c.tax == "LOW") / len(self.cities)
        k["pol"][yr] = {p: sum(1 for f in alive if f.policy == p) for p in POL2DOM}
        act = [o for o in self.live if o.alive]
        k["officers"][yr] = len(act)
        k["free"][yr] = sum(1 for o in act if o.fac is None)
        k["affiliated"][yr] = len(act) - k["free"][yr]
        aff = [o.loy for o in act if o.fac is not None and o.id != self.facs[o.fac].ruler]
        k["loy"][yr] = statistics.mean(aff) if aff else 0
        if k["indep"][yr] == 1 and self.unified is None:
            self.unified = yr

    def run(self, years=100):
        for _ in range(years * 12):
            self.step()
        self.record(min(100, self.month // 12))
        return self


def pct(xs, q):
    xs = sorted(xs)
    if not xs:
        return 0
    return xs[min(len(xs) - 1, int(q * len(xs)))]


VARIANTS = {"": {}, "noannex": {"ANNEX_ON": False}, "norefuse": {"REFUSE_ON": False}, "pridemodel": {"ANNEX_PRIDE_FORM": "model", "ANNEX_ACC_FORM": "add", "FICT_DEBUT": "model"}, "v022": {"ANNEX_ACC_FORM": "add", "FICT_DEBUT": "model"}}


def run_seed(args):
    seed, wm, v = args
    WM.update(wm)
    V.update(v)
    w = World(seed).run()
    w.cities = None   # 프로세스 사이로 돌려보낼 때 줄인다(집계는 k·ev·unified 만 씀)
    return w


def run_many(n, wm=None, v=None, workers=None, start=1):
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=workers) as ex:
        return list(ex.map(run_seed, [(s, wm or {}, v or {}) for s in range(start, start + n)]))


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    tag = sys.argv[2] if len(sys.argv) > 2 else ""
    WM.update(VARIANTS[tag])
    worlds = run_many(n, VARIANTS[tag])
    out = ["# v_world 결과 (12 문서 6.4)\n", f"시드 {n}개, 도시 {WM['N_CITY']}, 시작 세력 {WM['N_FAC']}, 시작 장수 {WM['N_OFF']}\n"]
    out.append("## A. 연도별 독립 세력 수 (종속국 제외, 시드 분포)\n")
    out.append("| 년 | 최소 | 중앙 | 최대 | 종속국 포함 세력(중앙) | 최대 세력 도시 몫(중앙) | 평균 금/도시(중앙) | 인구/시작(중앙) | 활동 장수(중앙) | 재야 비율(중앙) | 총 병력(중앙, 만) | 소속 장수 평균 충성(중앙) | 군량 1개월 미만 도시 | 감세 도시 |")
    out.append("|" + "---|" * 14)
    for y in (0, 5, 10, 20, 30, 40, 50, 60, 70, 80, 90, 99):
        fs = [w.k["indep"][y] if w.k["factions"][y] else w.k["indep"][max(i for i in range(101) if w.k["factions"][i])] for w in worlds]
        fa = [w.k["factions"][y] if w.k["factions"][y] else w.k["factions"][max(i for i in range(101) if w.k["factions"][i])] for w in worlds]
        ls = [w.k["leader_share"][y] for w in worlds]
        gs = [w.k["gold"][y] for w in worlds]
        ps = [w.k["pop"][y] for w in worlds]
        ofs = [w.k["officers"][y] for w in worlds]
        fr = [w.k["free"][y] / max(1, w.k["officers"][y]) for w in worlds]
        tr = [w.k["troops"][y] / 10000 for w in worlds]
        ly = [w.k["loy"][y] for w in worlds]
        sv = [w.k["starve"][y] for w in worlds]
        lt = [w.k["lowtax"][y] for w in worlds]
        out.append(f"| {y} | {min(fs)} | {statistics.median(fs):.0f} | {max(fs)} | {statistics.median(fa):.0f} | {statistics.median(ls):.0%} | {statistics.median(gs):,.0f} | "
                   f"{statistics.median(ps):.2f} | {statistics.median(ofs):.0f} | {statistics.median(fr):.0%} | {statistics.median(tr):.0f} | {statistics.median(ly):.0f} | {statistics.median(sv):.0%} | {statistics.median(lt):.0%} |")
    out.append("\n## B. 시드별 100년 요약\n")
    out.append("| 시드 | 통일 연도 | 소유 변경/년 | 변경 0인 5년 구간 수 | 원정/년 | 원정 실패율 | 출분/년(소속 대비) | 하야/년 | 독립 | 거병 | 계승 | 복속 | 복속 해제 |")
    out.append("|" + "---|" * 13)
    allc, allstall = [], []
    for w in worlds:
        yrs = 100
        ya = w.unified if w.unified is not None else 100      # 패권 확정 전까지만 변경·정체를 센다
        ch = sum(w.k["changes"][:ya]) / max(1, ya)
        stall = sum(1 for s in range(0, ya - 4, 5) if sum(w.k["changes"][s:s + 5]) == 0)
        camp = sum(w.k["campaigns"][:yrs])
        fails = sum(w.k["fails"][:yrs])
        aff = statistics.mean(w.k["affiliated"][1:yrs] or [1])
        dfr = sum(w.k["defect"][:yrs]) / yrs / max(1, aff)
        allc.append(ch)
        allstall.append(stall)
        out.append(f"| {w.seed} | {w.unified if w.unified is not None else '—'} | {ch:.1f} | {stall} | {camp / yrs:.1f} | {fails / max(1, camp):.0%} | "
                   f"{dfr:.1%} | {sum(w.k['resign'][:yrs]) / yrs:.1f} | {sum(w.k['secede'])} | {sum(w.k['uprise'])} | {sum(w.k['succession'])} | {sum(w.k['vassal'])} | {sum(w.k['vassal_free'])} |")
    out.append("\n## A2. 대방침 분포 (생존 세력 중 비율, 시드 합)\n")
    out.append("| 년 | " + " | ".join(POL2DOM) + " |")
    out.append("|" + "---|" * (len(POL2DOM) + 1))
    for y in (5, 20, 40, 60, 80):
        tot = {p: sum(w.k["pol"][y].get(p, 0) for w in worlds) for p in POL2DOM}
        s_ = max(1, sum(tot.values()))
        out.append(f"| {y} | " + " | ".join(f"{tot[p] / s_:.0%}" for p in POL2DOM) + " |")
    out.append("\n## B2. 금 싱크 (세계 합계 연평균, 시드 중앙)\n")
    out.append("| 구간 | 곡물 매입 | 병기 | 포상 |")
    out.append("|---|---|---|---|")
    for a_, b_ in ((0, 10), (10, 30), (30, 60), (60, 100)):
        row = []
        for key in ("grain_gold", "engine_gold", "reward_gold"):
            row.append(statistics.median(sum(w.k[key][a_:b_]) / (b_ - a_) for w in worlds))
        out.append(f"| {a_}~{b_ - 1}년 | " + " | ".join(f"{x:,.0f}" for x in row) + " |")
    sd = [d for w in worlds for d in w.k["siege_days"]]
    out.append("\n## C. 원정 시작 시점 수비 도시의 농성 가능 일수 (11 V4)\n")
    out.append("| 표본 | 10% | 25% | 중앙 | 75% | 90% | 90일 미만 비율 |")
    out.append("|---|---|---|---|---|---|---|")
    out.append(f"| {len(sd)} | {pct(sd, .1):.0f} | {pct(sd, .25):.0f} | {pct(sd, .5):.0f} | {pct(sd, .75):.0f} | {pct(sd, .9):.0f} | {sum(1 for d in sd if d < 90) / max(1, len(sd)):.0%} |")
    out.append("\n## F. 종속 · 평화 병합 (04 6.9, 12 R5)\n")
    out.append(f"병합 규칙 {'켬' if WM['ANNEX_ON'] else '끔'}. 시드별 100년 합계. '해제(압력)' 은 병합을 거절한 뒤 압력 기간에 일어난 독립 선언 수\n")
    out.append("| 시드 | 복속 | 복속 해제 | 해제(압력) | 병합 | 병합 도시 | 병합 거절 | 계승 기회 병합 | 60년 종속국 수 |")
    out.append("|" + "---|" * 9)
    for w in worlds:
        out.append(f"| {w.seed} | {sum(w.k['vassal'])} | {sum(w.k['vassal_free'])} | {sum(w.k['free_pressed'])} | {sum(w.k['annex'])} | "
                   f"{sum(w.k['annex_cities'])} | {sum(w.k['annex_refuse'])} | {sum(w.k['annex_succ'])} | {w.k['vassal_alive'][60]} |")
    vl = [x for w in worlds for x in w.k["vassal_life"]]
    fol = [sum(w.k["annex_follow"][0] for w in worlds), sum(w.k["annex_follow"][1] for w in worlds)]
    out.append("")
    out.append("| 지표 | 값 |")
    out.append("|---|---|")
    out.append(f"| 끝난 종속의 지속 년수 (표본 {len(vl)}) | 25% {pct(vl, .25):.0f} · 중앙 {pct(vl, .5):.0f} · 75% {pct(vl, .75):.0f} |")
    out.append(f"| 복속 해제 / 병합 (시드 중앙) | {statistics.median(sum(w.k['vassal_free']) for w in worlds):.0f} / {statistics.median(sum(w.k['annex']) for w in worlds):.0f} |")
    out.append(f"| 병합 때 옛 신하가 종주를 따른 비율 | {fol[0] / max(1, sum(fol)):.0%} (따름 {fol[0]}, 재야 {fol[1]}) |")
    out.append(f"| 30·60년 종속국 수 (중앙) | {statistics.median(w.k['vassal_alive'][30] for w in worlds):.0f} · {statistics.median(w.k['vassal_alive'][60] for w in worlds):.0f} |")
    uni60 = sum(1 for w in worlds if w.unified is not None and w.unified < 60)
    uni100 = sum(1 for w in worlds if w.unified is not None)
    out.append("\n## D. KPI 판정\n")
    out.append(f"- 60년 안 통일: {uni60}/{n}, 100년 안 통일: {uni100}/{n}")
    out.append(f"- 소유 변경/년 시드 중앙 {statistics.median(allc):.1f}, 변경 0인 5년 구간 합계 {sum(allstall)}")
    dfrs = [sum(w.k["defect"][:100]) / 100 / max(1, statistics.mean(w.k["affiliated"][1:100] or [1])) for w in worlds]
    out.append(f"- 출분/년(소속 대비) 시드 25% {pct(dfrs, .25):.2%} · 중앙 {statistics.median(dfrs):.2%} · 75% {pct(dfrs, .75):.2%}")
    i60 = [w.k["indep"][60] if w.k["factions"][60] else 1 for w in worlds]
    out.append(f"- 60년 독립 세력 수 시드 25% {pct(i60, .25)} · 중앙 {statistics.median(i60):.0f} · 75% {pct(i60, .75)}, 3~5 안에 든 시드 {sum(1 for x in i60 if 3 <= x <= 5)}/{n}")
    out.append("\n## G. 임무 거부 (02 10.1 거부 항, 12 R4)\n")
    out.append(f"거부 규칙 {'켬' if WM['REFUSE_ON'] else '끔'}. 내정 = 태수가 맡긴 그달 내정(거부하면 그달 일 안 함·공적 없음), 출진 = 원정 지휘 명령(Risk {WM['CAMP_RISK']}, 통솔 순 {WM['CAMP_ASK']}명까지). 값 = 시드 합 거부 / 하달\n")
    out.append("| 연대 | 내정 하달 | 내정 거부율 | 출진 하달 | 출진 거부율 | 거부 뒤 처벌 |")
    out.append("|---|---|---|---|---|---|")
    for a_, b_ in ((0, 20), (20, 40), (40, 60), (60, 80), (80, 100), (0, 100)):
        od = sum(sum(w.k["ord_dom"][a_:b_]) for w in worlds)
        rd = sum(sum(w.k["ref_dom"][a_:b_]) for w in worlds)
        oc = sum(sum(w.k["ord_camp"][a_:b_]) for w in worlds)
        rc = sum(sum(w.k["ref_camp"][a_:b_]) for w in worlds)
        pu = sum(sum(w.k["ref_punish"][a_:b_]) for w in worlds)
        out.append(f"| {a_}~{b_ - 1}년 | {od:,} | {rd / max(1, od):.1%} | {oc:,} | {rc / max(1, oc):.1%} | {pu:,} |")
    who = [c for w in worlds for c in w.k["ref_who"].values()]
    nall = sum(len(w.offs) for w in worlds)
    out.append(f"\n- 한 번이라도 거부한 장수: {len(who) / max(1, nall):.0%} (전체 등장 장수 {nall:,}), 거부한 장수의 거부 횟수 중앙 {pct(who, .5)} · 90% {pct(who, .9)}")
    out.append("\n## E. 연대기 표본 (시드 1, 사건 수 연대별)\n")
    w = worlds[0]
    out.append("| 연대 | 소유 변경 | 독립 | 거병 | 계승 | 멸망 | 세력 수(연대 끝) |")
    out.append("|---|---|---|---|---|---|---|")
    for d in range(0, 100, 10):
        dead = sum(1 for y, s in w.ev if d <= y < d + 10 and s.startswith("멸망"))
        out.append(f"| {d}~{d + 9} | {sum(w.k['changes'][d:d + 10])} | {sum(w.k['secede'][d:d + 10])} | {sum(w.k['uprise'][d:d + 10])} | "
                   f"{sum(w.k['succession'][d:d + 10])} | {dead} | {w.k['factions'][min(99, d + 9)]} |")
    open(f"out_world{'_' + tag if tag else ''}.md", "w", encoding="utf-8").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
