# 02 R-02-26 — dom_skim · sch_plot · brk_leak 안위 칸 −  → 0 의 영향 (12 문서 6.3 F 의 출처, v0.2.3)
# 실행: python -X utf8 -I v_covert.py   (결과: out_covert.md)
# v_agent 의 utility() · choose() · 원형을 그대로 쓰고, 세 행동만 후보에 더해 "그 행동을 고른 비율" 을 안위 − 와 0 으로 비교한다.
# 두 경우에 같은 난수열을 쓰므로 차이는 안위 칸 하나에서만 나온다.
import sys, random
sys.path.insert(0, ".")
import v_agent as A
from econ import V

# (태그, 02 v0.4 8.1 욕구 기호 공 재 권 안 유 대, 소요 일수, 위험 Risk, 추가 입력 설명)
COVERT = {
    "dom_skim": (["WEALTH", "COVERT", "BETRAY"], "0 ++ 0 {s} 0 −", 0, 0.10,
                 "착복 5% · 책략 60 → 발각 월 1% · 연 9~12%(11 11.9). Risk = 연 발각 0.10 (가정)"),
    "sch_plot": (["COVERT"], "+ 0 0 {s} 0 0", 10, 0.25,
                 "세력 계략(태수·도독). 발각 SCH_E0 0.25 안팎(11 11.7) = Risk. 위협도 0.5 를 직무 입력으로(W_DUTY · 0.5 · 책임감)"),
    "brk_leak": (["BETRAY", "COVERT"], "0 + 0 {s} 0 0", 0, 0.15,
                 "배신 관문 B 가 열린 장수(이탈 3단계, 대안 0.3)만. 서신 가로채기 0.15 (가정) = Risk. 타 세력 유대 0.3 을 관계 입력으로"),
}
SITU = {"dom_skim": "평시 소속 장수 (충성 60)", "sch_plot": "인접 적 위협이 있는 태수", "brk_leak": "이탈 3단계 장수 (대안 0.3)"}
N_OFF, N_DEC = 48, 60


def covert_u(o, act, safety):
    tags, syms, days, risk, _ = COVERT[act]
    A.ACTS[act] = (tags, syms.format(s=safety), days)
    U = A.utility(o, act, dict(duty=0.0, rel=0.0))
    extra = -V["W_RISK"] * risk * o.RA()
    if act == "sch_plot":
        extra += V["W_DUTY"] * 0.5 * o.resp()
    if act == "brk_leak":
        extra += V["W_REL"] * 0.3 + V["W_LS"]["TREAT"] * 0.3
    p = o.pers(tags)
    return U + (extra * p if extra >= 0 else extra / p)   # 02 6.1 Shape (P5: 음수는 Pers 로 나눔)


def run(act, safety):
    out = {}
    for arch in A.ARCH:
        hit = tot = 0
        for i in range(N_OFF):
            o = A.Off(i, arch, random.Random(1000 * i + 7919 * list(A.ARCH).index(arch) + sum(map(ord, act))))
            if act == "brk_leak":
                o.exit_stage, o.loyalty = 3, 30.0
            for _ in range(N_DEC):
                cands = [(a, A.utility(o, a, dict(duty=0.5, rel=0.3, alt=0.3, lord_score=0.4))) for a in A.PERSONAL + ["dom_work"]]
                cands = [(a, u) for a, u in cands if u is not None]
                cands.append((act, covert_u(o, act, safety)))
                a, _ = A.choose(o, cands)
                hit += a == act
                tot += 1
        out[arch] = hit / tot
    return out


def main():
    out = ["# v_covert 결과 (12 문서 6.3 F, 02 R-02-26)\n", "## F. 은밀 행동 안위 칸 − → 0 의 영향\n",
           f"원형마다 {N_OFF}명 × 판단 {N_DEC}번. 후보 = 개인 행동 6종 + 내정(직무 0.5) + 그 은밀 행동 하나. 값 = 그 은밀 행동을 고른 비율. "
           "안위 − 는 02 v0.4 8.1 그대로, 0 은 A18 규칙(확률 위험은 Risk 항에서만). 두 열은 같은 난수열이다\n"]
    for act, (_, _, _, _, note) in COVERT.items():
        a, b = run(act, "−"), run(act, "0")
        out += [f"\n### {act} — {SITU[act]}\n", f"입력: {note}\n", "| 원형 | 안위 − (지금) | 안위 0 | 배 |", "|---|---|---|---|"]
        for arch in A.ARCH:
            r = (b[arch] / a[arch]) if a[arch] > 0 else float("inf") if b[arch] > 0 else 1.0
            out.append(f"| {arch} | {a[arch]:.2%} | {b[arch]:.2%} | {'—' if r == float('inf') else f'{r:.2f}'} |")
        ma, mb = sum(a.values()) / len(a), sum(b.values()) / len(b)
        out.append(f"| **원형 평균** | {ma:.2%} | {mb:.2%} | {(f'{mb / ma:.2f}') if ma else '—'} |")
    open("out_covert.md", "w", encoding="utf-8").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
