# 11 v1.2.1 — 00 M30: 12 v0.2.3 알림 N14(가상 인물 품질 하락) · N13(병합 자존 가중) 회신 근거
# 실행: python -X utf8 -I v_m30.py  → out_m30.md
import os, sys, random, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import population as P
from growth import career, AGE_11
from field import clamp
import misc11 as M

out = ["# 00 M30 — 12 v0.2.3 N14 · N13 회신 근거 (`v_m30.py`)\n"]

# =====================================================================
# N14 — 가상 인물 등장 방식 후보와 활동 장수 품질 · 07 K12(90 이상 금지)
# =====================================================================
N = 3000
ARCHS = list(P.ARCH_TYPE)


def start_value_c(pot, age, gt, gap, floor_frac):
    pk = P.PEAK_AGE[gt]
    return pot if age >= pk else max(pot - gap * (pk - age), int(pot * floor_frac))


CANDS = {
    "G0 현행 (등장 16~30세, 전성기까지 해마다 −2, 하한 잠재/2)": dict(amin=16, amax=30, gap=2, floor=0.5),
    "G1 등장 20~30세": dict(amin=20, amax=30, gap=2, floor=0.5),
    "G2 등장 때 덜 자람 폭 절반 (해마다 −1)": dict(amin=16, amax=30, gap=1, floor=0.5),
    "G3 등장 즉시 전성기 (12 v0.2.2 모델)": dict(amin=16, amax=30, gap=0, floor=1.0),
}


def make_pool(cfg, seed=21):
    rng = random.Random(seed)
    pool = []
    for _ in range(N):
        k, o, pot, age, gt = P.gen(rng, "pot89", rng.choice(ARCHS), age=rng.randint(cfg["amin"], cfg["amax"]))
        cur = {s: start_value_c(pot[s], age, gt, cfg["gap"], cfg["floor"]) for s in P.STATS}
        end = int(clamp(round(rng.gauss(58, 8)), max(age + 5, 40), 75))          # 활동 끝 나이(가정)
        tal = int(round(clamp(rng.gauss(100, 15), 50, 150)))
        pool.append((k, cur, pot, age, gt, end, tal))
    return pool


def loader_path(cur, pot, age, gt, a, cfg):
    """12 v0.2.3 모델: 전성기까지 해마다 +2(G2 는 +1), 경험 성장·쇠퇴 없음"""
    if cfg["gap"] == 0:
        return pot
    pk = P.PEAK_AGE[gt]
    return pot if a >= pk else max(cur + cfg["gap"] * (a - age), 0) if cur < pot else pot


def exp_path(cur, pot, age, gt, end, tal, yearly, main):
    """06 3장 성장 규칙(11 8.3 나이 배율·쇠퇴 포함). 주 능력 yearly, 나머지 절반"""
    paths = {}
    for s in P.STATS:
        y = yearly if s == main else yearly / 2
        kind = "valor" if s == "valor" else "command" if s == "command" else "mind"
        paths[s] = career(cur[s], pot[s], gt, lambda a, y=y: y, start_age=age, end_age=end, table=AGE_11, kind=kind,
                          talent=tal, record=tuple(range(age, end + 1)))
    return paths


rows = []
for cn, cfg in CANDS.items():
    pool = make_pool(cfg)
    debut65 = sum(max(c.values()) >= 65 for _, c, *_ in pool) / N
    debut_sum = sorted(sum(c.values()) for _, c, *_ in pool)[N // 2]
    # 정상 상태: 활동 기간의 모든 해를 같은 무게로 센다(해마다 같은 수가 등장한다는 12 FICT_SPAWN 정상 상태 근사)
    ly_n = ly_65 = 0
    ex_n = ex_65 = 0
    hit90 = 0
    for k, cur, pot, age, gt, end, tal in pool:
        for a in range(age, end + 1):
            v = {s: min(pot[s], loader_path(cur[s], pot[s], age, gt, a, cfg)) for s in P.STATS}
            ly_n += 1; ly_65 += max(v.values()) >= 65
        main = max(P.STATS, key=lambda s: pot[s])
        paths = exp_path(cur, pot, age, gt, end, tal, 150, main)
        for a in range(age, end + 1):
            ex_n += 1; ex_65 += max(paths[s][a] for s in P.STATS) >= 65
    for k, cur, pot, age, gt, end, tal in pool[:1500]:
        main = max(P.STATS, key=lambda s: pot[s])
        paths = exp_path(cur, pot, age, gt, min(40, max(end, age)), tal, 250, main)
        hit90 += max(max(p.values()) for p in paths.values()) >= 90
    rows.append((cn, debut_sum, debut65, ly_65 / ly_n, ex_65 / ex_n, hit90 / 1500))

out.append("## N14 — 가상 인물 등장 방식 후보 (잠재는 모두 11 2.4 그대로: 상한 89 · A 1개)\n")
out.append(f"인물 {N}명/후보, 시드 21. 활동 끝 나이 gauss(58, 8)을 40~75로 자름(가정). \"정상 상태\" = 활동 기간의 모든 해를 같은 무게로 센 활동 장수 단면"
           "(해마다 같은 수가 등장하는 12 `FICT_SPAWN` 정상 상태의 근사). 90 도달은 연 경험 250(주 능력, 나머지 절반)으로 40세까지, 1,500명.\n")
out.append("| 후보 | 등장 현재값 합 중앙 | 등장 때 최고 능력 65+ | 정상 상태 65+ (12 모델: 전성기까지 +2) | 정상 상태 65+ (06 경험 성장, 연 150) | 40세까지 90 도달 (연 250) |")
out.append("|---|---|---|---|---|---|")
for cn, ds, d65, l65, e65, h90 in rows:
    out.append(f"| {cn} | {ds} | {d65:.1%} | {l65:.1%} | {e65:.1%} | {h90:.1%} |")
out.append("")

# =====================================================================
# N13 — 병합판 자존 항 후보
# =====================================================================
TAU = 0.25


def p_sig(x, tau=TAU, band=0.5):
    if x >= band: return 1.0
    if x <= -band: return 0.0
    return 1 / (1 + math.exp(-x / tau))


PR = {
    "Q0 현행 −0.50·(0.6야+0.4자)/100": lambda a, p: -0.50 * (0.6 * a + 0.4 * p) / 100,
    "Q1 가중 0.30": lambda a, p: -0.30 * (0.6 * a + 0.4 * p) / 100,
    "Q2 가중 0.50 · 50 중심": lambda a, p: -0.50 * ((0.6 * a + 0.4 * p) - 50) / 100,
    "Q3 가중 0.40 · 50 중심": lambda a, p: -0.40 * ((0.6 * a + 0.4 * p) - 50) / 100,
}
SCENES = [  # (이름, 기대 등급, 제시 등급, 자리, 계승, 야망, 자존)
    ("A 계승 직후 어린 후계(30·40), 도독·4(기대 4)", 4, 4, "VICEROY", True, 30, 40),
    ("B 야심가(85·80), 태수·3(기대 4)", 4, 3, "GOVERNOR", False, 85, 80),
    ("C 보통(55·55), 등급만·3(기대 4)", 4, 3, "RANK_ONLY", False, 55, 55),
    ("D 보통(55·55), 도독·4(기대 4)", 4, 4, "VICEROY", False, 55, 55),
]
out.append("## N13 — 병합판 자존 항 후보 (다른 항 합 0, τ 0.25, 02 6.4 확정 밴드 0.5)\n")
out.append("11 의도 기준(11.3): A ≥ 75% · B ≤ 35% · D 45~65%(협상) · D − C ≥ 10%p.\n")
out.append("| 후보 | " + " | ".join(s[0] for s in SCENES) + " | 종속 군주 무리: 최선 제시(도독·기대 등급) 평균 수락 | 최선 제시에도 10% 미만 | 의도 기준 |")
out.append("|---|" + "---|" * (len(SCENES) + 3))
rng = random.Random(13)
LORDS = [(clamp(rng.gauss(55, 18), 0, 100), clamp(rng.gauss(55, 18), 0, 100)) for _ in range(20000)]   # 군주 야망·자존(가정)
for qn, f in PR.items():
    ps = []
    for _, ex, of, post, succ, a, p in SCENES:
        x = M.DIP_W_ANNEX_POST * M.post_fit(ex, of, post) + (M.DIP_W_ANNEX_SUCC if succ else 0) + f(a, p)
        ps.append(p_sig(x))
    best = [p_sig(M.DIP_W_ANNEX_POST * M.post_fit(4, 4, "VICEROY") + f(a, p)) for a, p in LORDS]
    ok = ps[0] >= 0.75 and ps[1] <= 0.35 and 0.45 <= ps[3] <= 0.65 and ps[3] - ps[2] >= 0.10
    out.append(f"| {qn} | " + " | ".join(f"{x:.0%}" for x in ps) + f" | {sum(best) / len(best):.0%} | {sum(b < 0.10 for b in best) / len(best):.0%} | {'충족' if ok else '어긋남'} |")
out.append("")

text = "\n".join(out) + "\n"
open(os.path.join(HERE, "out_m30.md"), "w", encoding="utf-8").write(text)
print(text)
