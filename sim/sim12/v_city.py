# 도시 1곳 10년 수지 검증 — 12 문서 6.1 표의 출처
# 실행: python -X utf8 -I v_city.py  (결과: out_city.md)
import sys, random
sys.path.insert(0, ".")
from econ import *

KINDS = ["FARM", "MARKET", "PATROL", "RELIEF", "LEVY", "DRILL", "WALL"]
MAIN_SUB = {"FARM": ("adm", "cha"), "MARKET": ("adm", "cha"), "PATROL": ("cmd", "adm"), "RELIEF": ("cha", "adm"),
            "LEVY": ("cha", "cmd"), "DRILL": ("cmd", "war"), "WALL": ("adm", "cmd")}


class Off:
    def __init__(self, rng, rank):
        self.s = {k: rng.gauss(58, 10) for k in ("cmd", "war", "adm", "cha")}
        self.rank = rank


def needs(c, policy, threat):
    t = MX["DOM_TARGET"][policy]
    n = {
        "FARM": (t["agri"] * c.agri_cap() - c.agri) / (t["agri"] * c.agri_cap()),
        "MARKET": (t["comm"] * c.comm_cap() - c.comm) / (t["comm"] * c.comm_cap()),
        "PATROL": (t["order"] * 100 - c.order) / (t["order"] * 100),
        "RELIEF": (t["support"] * 100 - c.sup) / (t["support"] * 100),
        "LEVY": (c.troop_target(policy, threat) - c.troops) / max(1, c.troop_target(policy, threat)),
        "DRILL": (t["training"] * V["EC_TRAIN_MAX"] - c.training) / (t["training"] * V["EC_TRAIN_MAX"]),
        "WALL": (t["wall"] * c.wall_max - c.wall) / (t["wall"] * c.wall_max),
    }
    return {k: max(0.0, min(1.0, v)) for k, v in n.items()}


def run(name, size="MEDIUM", n_off=7, years=10, tax="NORMAL", war=None, seed=1, start=None, workdays=18, idle_from=None):
    rng = random.Random(seed)
    kw = dict(size=size, tax=tax)
    kw.update(dict(pop={"SMALL": 90000, "MEDIUM": 200000, "LARGE": 400000}[size],
                   gold={"SMALL": 2000, "MEDIUM": 5000, "LARGE": 12000}[size],
                   food={"SMALL": 45000, "MEDIUM": 100000, "LARGE": 220000}[size],
                   troops={"SMALL": 5000, "MEDIUM": 10000, "LARGE": 20000}[size]))
    if start:
        kw.update(start)
    c = City(**kw)
    offs = [Off(rng, r) for r in ([3] + [rng.choice([0, 1, 1, 2, 2, 3]) for _ in range(n_off - 1)])] if n_off else []
    gov = offs[0] if offs else None
    rows = []
    yr = dict(inc=0, sal=0, upk=0, dom=0, harv=0, eat=0)
    dev_year = None
    for m in range(years * 12):
        month = m % 12
        season = SEASON_OF_MONTH[month]
        active = offs if (idle_from is None or m < idle_from * 12) else []
        f0 = c.food
        inc = c.month_start(month, gov_cha=gov.s["cha"] if gov and active else 0)
        if month == 6:
            yr["harv"] += c.food - f0 + c.troops * V["EC_FOOD_PER_TROOP"]
        yr["eat"] += c.troops * V["EC_FOOD_PER_TROOP"] * (V["EC_WINTER_FOOD"] if season == "WINTER" else 1)
        yr["inc"] += inc
        yr["upk"] += c.upkeep() + c.last_troop_gold
        sal = sum(salary(o.rank) for o in offs)
        pay = min(sal, max(0, c.gold))
        c.gold -= pay
        yr["sal"] += pay
        # 시설: 금이 시설비 + 석 달 급여보다 많으면 시전 → 관개 → 병영 순
        for f in ("MARKET", "IRRIGATION", "BARRACKS", "DRILL_GROUND"):
            if active and f not in c.fac and len(c.fac) < cap(size, "EC_FAC_SLOTS") and c.gold > V["EC_FAC_COST"][f] + 3 * sal:
                c.gold -= V["EC_FAC_COST"][f]
                c.fac.add(f)
                break
        # 배정 (월 1회, 태수의 필요 벡터 탐욕 배정)
        threat = 0
        nd = needs(c, "BALANCED", threat)
        count = {k: 0 for k in KINDS}
        plan = []
        for o in active:
            best, bv = None, 0.08
            for k in KINDS:
                marg = (count[k] + 1) * crowd(count[k] + 1) - count[k] * crowd(count[k]) if count[k] else 1.0
                ms, ss = MAIN_SUB[k]
                v = nd[k] * marg * (0.6 + 0.4 * ability(o.s[ms], o.s[ss]))
                if v > bv:
                    best, bv = k, v
            if best:
                count[best] += 1
                plan.append((o, best))
        for o, k in plan:
            ms, ss = MAIN_SUB[k]
            dd = V["DOM_DAYS"][k]
            cost_day = (V["DOM_COST"].get(k, 0)) / dd if dd else 0
            days = workdays
            if k == "RELIEF":
                if c.food < V["DOM_COST"]["RELIEF_FOOD"]:
                    continue
                c.food -= V["DOM_COST"]["RELIEF_FOOD"] * days / dd
            else:
                spend = min(cost_day * days, max(0, c.gold))
                days = int(days * (spend / (cost_day * days))) if cost_day else days
                c.gold -= spend
                yr["dom"] += spend
            c.work(k, ability(o.s[ms], o.s[ss]), days, count[k], season, gov.s["adm"] if gov else 0)
        # 전시: 가을(9월)에 출진, 60일 원정, 30% 손실
        if war and month == 8 and c.troops > war:
            out = war
            c.troops -= out
            c.food -= out / 30 * 60 * 1.2
            c.troops += out * 0.7
        if dev_year is None and c.agri >= 0.7 * c.agri_cap():
            dev_year = (m + 1) / 12
        if month == 11:
            y = m // 12 + 1
            rows.append([y, round(c.pop), round(c.agri), round(c.comm), round(c.order), round(c.sup), round(c.troops),
                         round(c.training), round(c.gold), round(c.food), round(yr["inc"] / 12), round(yr["sal"] / 12),
                         round(yr["upk"] / 12), round(yr["dom"] / 12), round(yr["harv"]), round(yr["eat"]), len(c.fac)])
            yr = dict(inc=0, sal=0, upk=0, dom=0, harv=0, eat=0)
    return name, rows, dev_year, c


CASES = [
    ("C1 중형 · 장수 7명 · 평시", dict()),
    ("C2 소형 · 장수 3명 · 평시", dict(size="SMALL", n_off=3)),
    ("C3 대형 · 장수 12명 · 평시", dict(size="LARGE", n_off=12)),
    ("C4 중형 · 장수 2명 (인재 부족)", dict(n_off=2)),
    ("C5 중형 · 장수 7명 · 해마다 1만 출진·30% 손실", dict(war=10000)),
    ("C6 중형 · 장수 7명 · 중과세", dict(tax="HIGH")),
    ("C7 중형 · 5년 개발 후 장수가 모두 떠남", dict(idle_from=5)),
]

HDR = "| 년 | 인구 | 농업 | 상업 | 치안 | 민심 | 병력 | 훈련 | 금 | 군량 | 월 세수 | 월 급여 | 월 시설·병력 유지 | 월 내정비 | 연 수확 | 연 주둔 소비 | 시설 |"


def main():
    out = ["# v_city 결과 (12 문서 6.1)\n"]
    summary = []
    for name, kw in CASES:
        n, rows, dev, c = run(name, **kw)
        out.append(f"## {n}\n")
        out.append(HDR)
        out.append("|" + "---|" * 17)
        for r in rows:
            if r[0] in (1, 2, 3, 5, 7, 10):
                out.append("| " + " | ".join(f"{x:,}" if isinstance(x, int) else str(x) for x in r) + " |")
        out.append(f"\n농업 70% 도달: {f'{dev:.1f}년' if dev else '10년 안에 못 미침'}\n")
        r1, r10 = rows[0], rows[-1]
        summary.append((n, r1[10], r1[11] + r1[12] + r1[13], r10[10], r10[11] + r10[12] + r10[13], r10[14], r10[15], r10[6], r10[8], dev))
    out.append("## 요약\n")
    out.append("| 사례 | 1년차 월 세수 | 1년차 월 지출 | 10년차 월 세수 | 10년차 월 지출 | 10년차 연 수확 | 10년차 연 주둔 소비 | 10년차 병력 | 10년차 금 | 농업 70% 도달(년) |")
    out.append("|" + "---|" * 10)
    for s in summary:
        out.append("| " + " | ".join(f"{x:,}" if isinstance(x, int) else (f"{x:.1f}" if isinstance(x, float) else str(x if x is not None else "—")) for x in s) + " |")
    open("out_city.md", "w", encoding="utf-8").write("\n".join(out) + "\n")
    print("\n".join(out[-(len(summary) + 3):]))


if __name__ == "__main__":
    main()
