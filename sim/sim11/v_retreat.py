# 11 v1.1 3.8 — 자발 퇴각과 퇴각 실패 다음 날 불리 배율 검증 (05 v0.2 4.11)
import sys, random
sys.path.insert(0, ".")
import field as F

def run_case(mkA, mkB, n=3000, seed=11, **kw):
    rng = random.Random(seed)
    s = dict(Awin=0, Aret=0, Adest=0, Aloss=0.0, days=0, tries=0, fails=0, multi=0)
    for _ in range(n):
        A, B = mkA(), mkB(); r, d = F.fight(A, B, rng, **kw)
        s["Awin"] += r > 0; s["Aret"] += A.fate == "RETREAT"; s["Adest"] += A.fate == "DESTROYED"
        s["Aloss"] += A.lost / A.start; s["days"] += d; s["tries"] += A.ret_tries; s["fails"] += A.ret_fails
        s["multi"] += A.ret_fails >= 1
    return {k: v / n for k, v in s.items()} | {"fail_rate": s["fails"] / max(1, s["tries"])}

def mk(cmd, troops, vol=None, **kw):
    def f():
        u = F.Unit(cmd, troops, **kw); u.vol_ret = vol; return u
    return f

SCEN = [
 ("R1 지휘 70 대 70, 1만:1만", 70, 10000, {}, 70, 10000, {}, {}),
 ("R2 지휘 60 대 90, 1만:1만", 60, 10000, {}, 90, 10000, {}, {}),
 ("R3 지휘 70 1만 대 70 기병 1.5만, 평지", 70, 10000, {}, 70, 15000, {"troop": "CAVALRY"}, {}),
 ("R4 지휘 70 대 70, 숲(좁음), 상대 기병 아님", 70, 10000, {}, 70, 10000, {}, {"terrain": "FOREST", "frontage": "NARROW"}),
]
POL = [("끝까지 싸움(패주만)", None), ("사기 40 아래면 퇴각", 40), ("사기 50 아래면 퇴각", 50)]

if __name__ == "__main__":
    out = []
    out.append("## A. 정책 비교 (확정값 RET_FAIL_TAKE 1.15, RET_FAIL_MOR 5)\n")
    out.append("| 장면 | A 정책 | A 승 | A 퇴각 성공 | A 궤멸 | A 손실 | 평균 일수 | 퇴각 판정 실패율 |\n|---|---|---|---|---|---|---|---|")
    for name, ca, ta, ka, cb, tb, kb, kw in SCEN:
        for pn, vol in POL:
            r = run_case(mk(ca, ta, vol, **ka), mk(cb, tb, None, **kb), **kw)
            out.append(f"| {name} | {pn} | {r['Awin']:.0%} | {r['Aret']:.0%} | {r['Adest']:.0%} | {r['Aloss']:.0%} | {r['days']:.1f} | {r['fail_rate']:.0%} |")
    out.append("\n## B. 퇴각 실패 다음 날 불리 후보 비교 (A 정책 = 사기 40 아래면 퇴각)\n")
    out.append("| 장면 | 받는 피해 배율 | 사기 하락 | A 궤멸 | A 손실 | 실패를 한 번 이상 겪은 판 | 그 판의 A 손실 |\n|---|---|---|---|---|---|---|")
    for name, ca, ta, ka, cb, tb, kb, kw in SCEN:
        for xt, mor in [(1.00, 0), (1.00, 5), (1.15, 5), (1.30, 8)]:
            F.RET_FAIL_TAKE, F.RET_FAIL_MOR = xt, mor
            rng = random.Random(23); n = 3000; dest = loss = cnt = closs = 0
            for _ in range(n):
                A, B = mk(ca, ta, 40, **ka)(), mk(cb, tb, None, **kb)(); F.fight(A, B, rng, **kw)
                dest += A.fate == "DESTROYED"; loss += A.lost / A.start
                if A.ret_fails: cnt += 1; closs += A.lost / A.start
            out.append(f"| {name} | ×{xt:.2f} | −{mor} | {dest/n:.0%} | {loss/n:.0%} | {cnt/n:.0%} | {closs/max(1,cnt):.0%} |")
    F.RET_FAIL_TAKE, F.RET_FAIL_MOR = 1.15, 5
    print("\n".join(out))
