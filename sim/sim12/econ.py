# 04 3.4·3.5·4.1 도시 경제 공식 — 12 값으로 계산 (월 단위 근사)
import math
from params12 import ROWS, MATS

V = {r["key"]: r["value"] for r in ROWS}
MX = {m["key"]: m["rows"] for m in MATS}
SIZE = MX["도시 규모별 상한·초기값"]
RANK = MX["관직 등급표"]
SEASON_OF_MONTH = ["SPRING"] * 3 + ["SUMMER"] * 3 + ["AUTUMN"] * 3 + ["WINTER"] * 3


def cap(size, key):
    return SIZE[key][size]


def order_mult(order):
    return V["EC_ORDER_MIN"] + (1 - V["EC_ORDER_MIN"]) * order / 100.0


def growth_factor(sup, order):
    g = V["EC_GROWTH"]
    return max(g["MIN"], min(g["MAX"], g["A"] + g["B"] * (0.6 * sup + 0.4 * order) / 100.0))


def gold_income(c):
    k = (V["EC_GOLD_K"] * (c.pop / V["EC_POP_NORM"])
         * (V["EC_COMM_W"] * c.comm / V["EC_COMM_NORM"] + V["EC_GOLD_FLOOR"])
         * order_mult(c.order) * V["EC_TAX_MULT"][c.tax])
    if c.besieged:
        k *= V["EC_SIEGE_INCOME_MULT"]
    return k


def harvest(c, disaster=1.0):
    h = (V["EC_FOOD_K"] * (c.pop / V["EC_POP_NORM"])
         * (V["EC_AGRI_W"] * c.agri / V["EC_AGRI_NORM"] + V["EC_FOOD_FLOOR"])
         * order_mult(c.order) * V["EC_TAX_MULT_FOOD"][c.tax] * disaster)
    if c.besieged:
        h *= V["EC_SIEGE_HARVEST_MULT"]
    return h


def salary(rank):
    return V["PER_SALARY"][str(rank)]


def ability(main, sub):
    return (V["DOM_W_MAIN"] * main + V["DOM_W_SUB"] * sub) / 100.0


def crowd(n):
    return 1.0 / (1.0 + V["DOM_CROWD"] * (n - 1))


def saturation(cur, mx):
    if mx <= 0:
        return 1.0
    return max(V["DOM_SAT_MIN"], (1 - cur / mx) ** V["DOM_SAT_EXP"])


def dom_season(kind, season):
    t = MX["DOM_SEASON"]
    if kind == "FARM":
        return t["FARM"][season]
    if kind in ("WALL", "GATE", "RAMPART", "ROAD_FIX", "ROAD_UP", "RELAY", "BUILD"):
        return t["WALL·GATE·RAMPART·ROAD_FIX·ROAD_UP·RELAY·BUILD"][season]
    return 1.0


def size_mult(troops):
    s = V["MV_SIZE"]
    return max(s["MIN"], min(1.0, 1 - s["K"] * math.log2(max(troops, s["REF"]) / s["REF"])))


class City:
    def __init__(self, size="MEDIUM", pop=200000, agri=None, comm=None, order=60, sup=60, gold=5000, food=100000,
                 troops=10000, tax="NORMAL", training=40, wall=None):
        self.size = size
        self.pop = pop
        self.agri = agri if agri is not None else 0.35 * cap(size, "EC_AGRI_MAX")
        self.comm = comm if comm is not None else 0.35 * cap(size, "EC_COMM_MAX")
        self.order = order
        self.sup = sup
        self.gold = gold
        self.food = food
        self.troops = troops
        self.tax = tax
        self.training = training
        self.wall_max = SIZE["초기 성벽 wall_max"][size]
        self.wall = wall if wall is not None else self.wall_max
        self.besieged = False
        self.fac = set()

    def agri_cap(self):
        return cap(self.size, "EC_AGRI_MAX") + (V["EC_FAC_AGRI"] if "IRRIGATION" in self.fac else 0)

    def comm_cap(self):
        return cap(self.size, "EC_COMM_MAX") + (V["EC_FAC_COMM"] if "MARKET" in self.fac else 0)

    def troop_cap(self):
        return cap(self.size, "EC_TROOP_CAP") + (V["EC_FAC_TROOP"] if "BARRACKS" in self.fac else 0)

    def expected_harvest(self):
        return harvest(self)

    def troop_target(self, policy="BALANCED", threat=0.0):
        t = MX["DOM_TARGET"][policy]["troops"] * self.troop_cap()
        t = max(t, V["DOM_TROOP_FLOOR"][self.size], threat * V["DOM_THREAT_RATIO"])
        rich = V["DOM_TROOP_FOOD_CAP_RICH"]
        k = V["DOM_TROOP_FOOD_CAP"]
        rm = getattr(self, "rich_months", 0)
        if "MARKET" in self.fac and rm > rich["FROM_MONTHS"]:
            k += (rich["CAP"] - k) * min(1.0, (rm - rich["FROM_MONTHS"]) / (rich["FULL_MONTHS"] - rich["FROM_MONTHS"]))
        food_cap = self.expected_harvest() / 12.0 * k
        return min(t, food_cap)

    def upkeep(self):
        return sum(V["EC_FAC_UPKEEP"][f] for f in self.fac)

    def month_start(self, month, gov_cha=60, war_near=False):
        """04 3.4 월초 경제 (급여 제외). 반환: 세수"""
        season = SEASON_OF_MONTH[month]
        g = gold_income(self)
        self.gold += g
        self.gold -= self.upkeep()
        tg = self.troops * V["EC_TROOP_GOLD"]
        if self.gold >= tg:
            self.gold -= tg
        else:
            self.gold = 0
            d = self.troops * V["EC_TROOP_GOLD_SHORT"]["DESERT"]
            self.troops -= d
            self.pop += d * V["EC_DESERT_TO_POP"]
            self.deserted = getattr(self, "deserted", 0) + d
        self.last_troop_gold = tg
        need = self.troops * V["EC_FOOD_PER_TROOP"] * (V["EC_WINTER_FOOD"] if season == "WINTER" else 1.0)
        famine = False
        if self.food >= need:
            self.food -= need
        else:
            self.food = 0
            famine = True
            d = self.troops * V["EC_DESERT_RATE"]
            self.troops -= d
            self.pop += d * V["EC_DESERT_TO_POP"]
            self.deserted = getattr(self, "deserted", 0) + d
            self.famine_months = getattr(self, "famine_months", 0) + 1
        gr = V["EC_POP_GROWTH"] * growth_factor(self.sup, self.order) * V["EC_SEASON_POP"][season]
        if famine:
            gr = V["EC_POP_GROWTH"] * V["EC_FAMINE_POP"]
        self.pop = min(cap(self.size, "EC_POP_CAP"), self.pop * (1 + gr))
        if self.sup < V["EC_SUP_FLIGHT"]:
            self.pop -= self.pop * V["EC_FLIGHT_RATE"]
        target = V["EC_SUP_BASE"] - V["EC_TAX_SUP"][self.tax] + V["EC_SUP_GOV"] * gov_cha / 100.0
        self.sup += V["EC_SUP_DRIFT"] * (target - self.sup)
        self.order -= V["EC_ORDER_DECAY"] * (1 + (V["EC_ORDER_WAR"] if war_near else 0))
        self.order = max(0, self.order)
        self.agri -= V["EC_DEV_DECAY"] * self.agri
        self.comm -= V["EC_DEV_DECAY"] * self.comm
        self.training = max(0, self.training - V["EC_TRAIN_DECAY"])
        sp = V["EC_FOOD_SPOIL"]
        excess = self.food - sp["KEEP_MONTHS"] * self.troops * V["EC_FOOD_PER_TROOP"]
        if excess > 0:
            self.food -= excess * sp["RATE"] * (sp["GRANARY_MULT"] if "GRANARY" in self.fac else 1.0)
        if month == 6:  # 7월 1일 수확
            self.food += harvest(self)
        return g

    def work(self, kind, abil, days, n_same, season, gov_admin=60):
        """한 장수가 days 일 동안 kind 작업. 하루씩 포화를 다시 계산"""
        k = V["DOM_K"][kind]
        gb = 1 + V["DOM_GOV_BONUS"] * gov_admin / 100.0
        for _ in range(int(days)):
            base = k * abil * dom_season(kind, season) * crowd(n_same) * gb
            if kind == "FARM":
                self.agri += base * saturation(self.agri, self.agri_cap())
            elif kind == "MARKET":
                self.comm += base * saturation(self.comm, self.comm_cap())
            elif kind == "PATROL":
                self.order = min(100, self.order + base * saturation(self.order, 100))
            elif kind == "RELIEF":
                self.sup = min(100, self.sup + base * saturation(self.sup, 100))
            elif kind == "LEVY":
                add = base * V["EC_LEVY_PER"] * saturation(self.troops, self.troop_cap())
                if self.sup < V["DOM_LEVY_MIN_SUP"]:
                    return
                self.troops += add
                self.pop -= add
                self.sup -= V["DOM_LEVY_SUP"]
                tot = self.troops
                self.training = self.training * (tot - add) / max(1, tot)
            elif kind == "DRILL":
                mx = V["EC_TRAIN_MAX"] + (V["EC_FAC_TRAIN"] if "DRILL_GROUND" in self.fac else 0)
                self.training = min(mx, self.training + base * saturation(self.training, mx))
            elif kind == "WALL":
                self.wall = min(self.wall_max, self.wall + base)
