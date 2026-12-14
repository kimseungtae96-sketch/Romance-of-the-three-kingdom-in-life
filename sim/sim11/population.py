# 11 문서 2.4·2.5 가상 인물 능력치 생성 규칙 검증 (v1.2: 07 K12 · R-07-16 — 상한 89, A 등급 1개)
# 실행: python -X utf8 -I population.py  → out_population.md
import random, sys
sys.path.insert(0, ".")
from field import clamp
from growth import career, AGE_11

STATS = ["command", "valor", "wit", "admin", "charisma"]
KO = {"command": "지휘", "valor": "무용", "wit": "책략", "admin": "행정", "charisma": "인망"}
TYPES = {  # 유형: (v1.1 가중치, 주 능력, 부 능력 후보)
    "장수형": (20, ["command"], ["valor", "wit"]),
    "맹장형": (18, ["valor"], ["command"]),
    "참모형": (15, ["wit"], ["admin", "charisma"]),
    "목민형": (17, ["admin"], ["charisma", "wit"]),
    "사절형": (10, ["charisma"], ["wit", "admin"]),
    "범용형": (20, [], []),
}
# v1.2: 02 3.5 원형 → 유형 가중 (07 9.2 단계 4·6. 원형은 07이 균등 추첨)
ARCH_TYPE = {
    "충직한 무인": {"맹장형": 45, "장수형": 30, "범용형": 25},
    "호방한 협객": {"맹장형": 45, "사절형": 25, "범용형": 30},
    "자존심 센 맹장": {"맹장형": 55, "장수형": 25, "범용형": 20},
    "야심가": {"장수형": 55, "사절형": 20, "범용형": 25},
    "청렴한 관리": {"목민형": 60, "참모형": 15, "범용형": 25},
    "기회주의자": {"사절형": 55, "목민형": 20, "범용형": 25},
    "은둔 명사": {"참모형": 60, "목민형": 15, "범용형": 25},
    "신중한 책사": {"참모형": 55, "장수형": 20, "범용형": 25},
}
FICT_CAP = 89        # S 등급(90~) 금지 (07 K12)
A_FLOOR = 80         # A 등급 하한
A_MAX = 1            # A 이상 능력 수 상한 (07 K12)
GAP_MU = [(15, 22), (20, 15), (25, 9), (30, 5), (35, 2)]


def pick_type(rng, arch=None):
    if arch is None:
        return rng.choices(list(TYPES), [v[0] for v in TYPES.values()])[0]
    t = ARCH_TYPE[arch]
    return rng.choices(list(t), list(t.values()))[0]


def musd(s, k, sub):
    _, main, _ = TYPES[k]
    if s in main: return 72, 9
    if s in sub: return 62, 10
    if k == "범용형": return 58, 9
    return 46, 12


def draw(rng, mu, sd, hi, mode):
    if mode == "v11":
        return int(round(clamp(rng.gauss(mu, sd), 10, 95)))
    if mode == "clamp":
        return int(round(clamp(rng.gauss(mu, sd), 10, hi)))
    # resample: [10, hi] 밖이면 다시 뽑는다(최대 20회, 그 뒤 clamp)
    for _ in range(20):
        x = int(round(rng.gauss(mu, sd)))
        if 10 <= x <= hi:
            return x
    return int(clamp(x, 10, hi))


PEAK_AGE = {"EARLY": 28, "STANDARD": 32, "LATE": 35}   # 11 8.6 권장값
GAP_PER_YEAR = 2                                         # 07 8.5 · 06 3.11


def start_value(pot, age, gt):
    """07 8.5 · 06 3.11 시작 능력(성장 쪽). 가상 인물은 16~30세에 등장하므로 쇠퇴 쪽은 쓰지 않는다"""
    pk = PEAK_AGE[gt]
    return pot if age >= pk else max(pot - GAP_PER_YEAR * (pk - age), pot // 2)


def gen(rng, mode="pot89", arch=None, age=None):
    """mode: v11(옛 식: 현재값을 뽑고 잠재 = 현재 + 나이별 차, 상한 95·100)
             cur89(옛 식 + 현재·잠재 상한 89, 89 초과면 다시 뽑기, A 1개)
             pot89(v1.2 확정: 잠재를 유형 분포에서 89 이하로 뽑고 A 1개, 현재 = 07 로더 식)"""
    k = pick_type(rng, arch)
    _, main, subs = TYPES[k]
    sub = rng.sample(subs, 1) if subs else []
    if age is None:
        age = rng.randint(16, 30)
    gt = rng.choices(["EARLY", "STANDARD", "LATE"], [25, 50, 25])[0]
    if mode == "pot89":
        pot = {s: draw(rng, *musd(s, k, sub), FICT_CAP, "resample") for s in STATS}
        hi = sorted(STATS, key=lambda s: -pot[s])
        for s in hi[A_MAX:]:
            if pot[s] >= A_FLOOR:
                pot[s] = draw(rng, *musd(s, k, sub), A_FLOOR - 1, "resample")
        o = {s: start_value(pot[s], age, gt) for s in STATS}
        return k, o, pot, age, gt
    o = {s: draw(rng, *musd(s, k, sub), FICT_CAP, "resample" if mode == "cur89" else "v11") for s in STATS}
    if mode == "cur89":
        hi = sorted(STATS, key=lambda s: -o[s])
        for s in hi[A_MAX:]:
            if o[s] >= A_FLOOR:
                o[s] = draw(rng, *musd(s, k, sub), A_FLOOR - 1, "resample")
    pot = {}
    for s in STATS:
        mu = [m for a, m in GAP_MU if age >= a][-1] if age >= 15 else 22
        sd = 6 if age < 25 else 3
        cap = 100 if mode == "v11" else FICT_CAP
        pot[s] = int(round(clamp(o[s] + rng.gauss(mu, sd), o[s], cap)))
    return k, o, pot, age, gt


def grade(v):
    return "절륜" if v >= 90 else "영걸" if v >= 80 else "수재" if v >= 65 else "준재" if v >= 50 else "범재"


def table(pool, title):
    N = len(pool)
    bins = [(90, 101), (89, 90), (80, 89), (70, 80), (50, 70), (1, 50)]
    out = [f"### {title}\n", "| 능력 | 평균 | 90+ | 89 (상한값) | 80~88 | 70~79 | 50~69 | 1~49 |", "|---|---|---|---|---|---|---|---|"]
    for s in STATS:
        vs = [o[s] for _, o, _, _, _ in pool]
        out.append(f"| {KO[s]} | {sum(vs) / N:.1f} | " + " | ".join(f"{sum(lo <= v < hi for v in vs) / N:.1%}" for lo, hi in bins) + " |")
    tot = sorted(sum(o.values()) for _, o, _, _, _ in pool)
    mx = [max(o.values()) for _, o, _, _, _ in pool]
    a2 = sum(sum(v >= 80 for v in o.values()) >= 2 for _, o, _, _, _ in pool) / N
    potmx = sum(max(p.values()) >= 90 for _, _, p, _, _ in pool) / N
    out.append("")
    out.append(f"- 합계: 평균 {sum(tot) / N:.0f}, 중앙값 {tot[N // 2]}, 상위 10% {tot[9 * N // 10]}, 상위 1% {tot[99 * N // 100]}")
    out.append("- 최고 능력 등급: " + ", ".join(f"{g} {sum(grade(m) == g for m in mx) / N:.1%}" for g in ("절륜", "영걸", "수재", "준재", "범재")))
    out.append(f"- A 등급(80+) 능력이 2개 이상인 인물: {a2:.2%} · 잠재 90+ 능력이 있는 인물: {potmx:.2%}")
    out.append("")
    return out


def type_mix(n=40000, seed=5):
    rng = random.Random(seed)
    archs = list(ARCH_TYPE)
    c = {}
    for _ in range(n):
        k = pick_type(rng, rng.choice(archs))
        c[k] = c.get(k, 0) + 1
    return {k: c.get(k, 0) / n for k in TYPES}


def grow(pool, yearly, rng):
    """06 3장 성장 규칙(growth.career, 11 나이 배율)으로 등장 나이부터 55세까지. 능력마다 독립(연 경험은 주 능력 기준 yearly, 나머지 절반)"""
    hit40 = hit55 = 0
    peak32 = []
    for k, o, pot, age, gt in pool:
        tal = int(round(clamp(rng.gauss(100, 15), 50, 150)))
        best40 = best55 = 0
        v32 = {}
        main = max(STATS, key=lambda x: pot[x])
        for s in STATS:
            y = yearly if s == main else yearly / 2
            kind = "valor" if s == "valor" else "command" if s == "command" else "mind"
            r = career(o[s], pot[s], gt, lambda a, y=y: y, start_age=age, end_age=55, table=AGE_11, kind=kind,
                       talent=tal, record=tuple(range(age, 56)))
            best40 = max(best40, max(v for a, v in r.items() if a <= 40))
            best55 = max(best55, max(r.values()))
            v32[s] = r.get(32, o[s])
        hit40 += best40 >= 90
        hit55 += best55 >= 90
        peak32.append(v32)
    return hit40 / len(pool), hit55 / len(pool), peak32


if __name__ == "__main__":
    N = 20000
    out = ["# 2.4·2.5 가상 인물 생성 검증 (v1.2, `population.py`)\n",
           "원형은 07 9.2 단계 4처럼 8종 균등, 유형은 v1.2 원형 대응표, 등장 나이 16~30세 균등, 시드 21.\n"]
    archs = list(ARCH_TYPE)
    pools = {}
    for mode, title in (("v11", "후보 0 — v1.1 식 그대로 (현재값 상한 95, 잠재 = 현재 + 나이별 차, 상한 100)"),
                        ("cur89", "후보 1 — v1.1 식 + 현재·잠재 상한 89(초과면 다시 뽑기) + A 1개"),
                        ("pot89", "후보 2 — 잠재를 먼저 뽑음(상한 89, A 1개), 현재 = 07 로더 식 (v1.2 확정)")):
        rng = random.Random(21)
        pools[mode] = [gen(rng, mode, rng.choice(archs)) for _ in range(N)]
        out += table(pools[mode], title + " · 등장 시점 현재값")
    out += table([(k, p, p, a, g) for k, o, p, a, g in pools["pot89"]], "후보 2의 잠재(= 전성기 값) 분포 — 2.3 명부 분포와 비교하는 값")
    rng = random.Random(21)
    def gen_low(rng):
        k = pick_type(rng, rng.choice(archs)); _, main, subs = TYPES[k]; sub = rng.sample(subs, 1) if subs else []
        o = {}
        for s in STATS:
            mu, sd = musd(s, k, sub)
            if s in main: mu = 66
            o[s] = int(round(clamp(rng.gauss(mu, sd), 10, 95)))
        return k, o, dict(o), 20, "STANDARD"
    out += table([gen_low(rng) for _ in range(N)], "후보 3 — 상한 없이 주 능력 평균 72 → 66 (참고)")
    out.append("### 원형 → 유형 대응으로 생기는 유형 비율 (v1.1 가중과 비교)\n")
    tm = type_mix()
    out.append("| 유형 | v1.1 가중 | v1.2 원형 대응 결과 |")
    out.append("|---|---|---|")
    for k, (w, _, _) in TYPES.items():
        out.append(f"| {k} | {w}% | {tm[k]:.1%} |")
    out.append("\n### 플레이 중 성장으로 어느 능력이든 90+에 닿는 인물 비율 (06 3장 성장 규칙, 인물 4,000명)\n")
    out.append("| 후보 | 연 경험 (주 능력, 나머지는 절반) | 40세까지 | 55세까지 |")
    out.append("|---|---|---|---|")
    for mode in ("v11", "cur89", "pot89"):
        for y in (150, 250, 350):
            a, b, _ = grow(pools[mode][:4000], y, random.Random(9))
            out.append(f"| {mode} | {y} | {a:.1%} | {b:.1%} |")
    a, b, p32 = grow(pools["pot89"][:4000], 250, random.Random(9))
    out.append("\n### 후보 2, 연 250으로 자란 32세 시점 분포\n")
    out += table([(None, v, v, 32, None) for v in p32], "후보 2 · 32세 (연 250)")[1:]
    open("out_population.md", "w", encoding="utf-8").write("\n".join(out) + "\n")
    print("\n".join(out))
