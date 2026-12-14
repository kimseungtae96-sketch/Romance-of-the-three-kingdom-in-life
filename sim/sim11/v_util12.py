# 11 v1.2 — 12 v0.2.1 v_agent 의 효용 분포 측정 (인사·외교 판정 가중의 단위 근거, 11 11.4)
# 12 의 v_agent.py 를 그대로 불러 choose() 호출마다 (1등 효용, 2등 효용, τ, 후보 수)를 기록한다.
# 실행: python -X utf8 -I v_util12.py  → out_util12.md
import sys, os, math, random, statistics
HERE = os.path.dirname(os.path.abspath(__file__))
SIM12 = os.path.join(HERE, "..", "sim12")
sys.path.insert(0, SIM12)
os.chdir(SIM12)                       # v_agent 는 sys.path "." 와 상대 경로로 params 를 읽는다
import v_agent as VA

REC = []
_orig_choose = VA.choose


def rec_choose(o, cands):
    us = sorted((u for _, u in cands), reverse=True)
    if len(us) >= 2:
        REC.append((us[0], us[1], o.tau(), len(us), o.arch, o.status))
    return _orig_choose(o, cands)


VA.choose = rec_choose


def pct(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))]


def main():
    archs = list(VA.ARCH)
    for a in archs:
        for seed in range(4):
            VA.simulate(["청렴한 관리"] + [a] * 8, seed=seed + 1)
            VA.simulate(["청렴한 관리"] + [a] * 4, seed=seed + 90, n_extra_free=4)
    out = ["# 12 v_agent 효용 분포 (11 v1.2 11.4 근거)\n",
           f"원형 8종 × 소속 8명·재야 4명 × 시드 4, 2년. 판단 {len(REC):,}회 (후보 2개 이상인 판단만).\n"]
    top = [r[0] for r in REC]
    mar = [r[0] - r[1] for r in REC]
    taus = [r[2] for r in REC]
    out.append("| 값 | p10 | p25 | p50 | p75 | p90 |")
    out.append("|---|---|---|---|---|---|")
    for name, xs in (("1등 효용 U", top), ("1등 − 2등 (판단 여유)", mar), ("τ (반응 온도)", taus)):
        out.append(f"| {name} | " + " | ".join(f"{pct(xs, q):.3f}" for q in (0.1, 0.25, 0.5, 0.75, 0.9)) + " |")
    out.append("")
    out.append("**뒤집힘률** — 2등 후보에 효용 w 를 더했을 때 1등이 바뀌는 판단의 비율(어떤 항이 판단을 얼마나 흔드는지의 척도)\n")
    out.append("| w | 0.05 | 0.10 | 0.15 | 0.20 | 0.30 | 0.40 | 0.50 | 0.60 |")
    out.append("|---|---|---|---|---|---|---|---|---|")
    out.append("| 뒤집힘률 | " + " | ".join(f"{sum(m < w for m in mar) / len(mar):.0%}" for w in (0.05, 0.10, 0.15, 0.20, 0.30, 0.40, 0.50, 0.60)) + " |")
    out.append("")
    out.append("**원형별 판단 여유 중앙값 · τ**\n")
    out.append("| 원형 | 여유 p50 | 여유 p75 | τ |")
    out.append("|---|---|---|---|")
    for a in archs:
        m = [r[0] - r[1] for r in REC if r[4] == a]
        t = [r[2] for r in REC if r[4] == a]
        out.append(f"| {a} | {statistics.median(m):.3f} | {pct(m, 0.75):.3f} | {statistics.median(t):.3f} |")
    out.append("")
    out.append("**2지선다 반응 판단의 수락 확률** — 02 6.4 선택 규칙(`SELECT_BAND` 0.5 안이면 exp((u−u_max)/τ) 비례 추첨)\n")
    out.append("| 수락 − 거절 효용 차 | −0.40 | −0.20 | −0.10 | 0 | +0.10 | +0.20 | +0.40 |")
    out.append("|---|---|---|---|---|---|---|---|")
    for t in (0.125, 0.175, 0.25):
        def p(d):
            if d >= 0.5: return 1.0
            if d <= -0.5: return 0.0
            return 1 / (1 + math.exp(-d / t))
        out.append(f"| τ {t} | " + " | ".join(f"{p(d):.0%}" for d in (-0.4, -0.2, -0.1, 0, 0.1, 0.2, 0.4)) + " |")
    text = "\n".join(out) + "\n"
    open(os.path.join(HERE, "out_util12.md"), "w", encoding="utf-8").write(text)
    print(text)


if __name__ == "__main__":
    main()
