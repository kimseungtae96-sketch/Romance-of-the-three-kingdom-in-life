# 반응 판단의 설득 상한 REACT_SWAY_CAP (02 6.4 v0.4.1, 11 D15, 02 R-02-30) — 12 문서 6.3 G 의 출처
# 11 v1.2.1 11.5 · 11.6 사례(sim11/judge12.py 의 제도 입력, 11 소유 값)를 02 6.4 설득 묶음 / 내용 묶음으로 나눠
# sway_eff = CAP · tanh(sway / CAP) 를 넣고 수락 확률을 다시 계산한다. 실행: python -X utf8 -I v_sway.py  (결과: out_sway.md)
import sys, os, math
sys.path.insert(0, ".")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "sim11"))
from econ import V
import judge12 as J   # 11 소유 — 읽기만 한다

TAU = 0.24                      # 11 11.4 사례 τ (v_agent 중앙값)
BASES = (-0.20, 0.0, 0.10)      # 11 사례의 기준 효용 차: 어려움 / 반반 / 쉬움
BAND = V["SELECT_BAND"]
SWAY_R02 = ("인망", "방문", "설전")                          # 02 6.4 설득 묶음 (R02 · R03 · 포로판)
SWAY_R12 = ("사절 인망", "사절 명성", "설전", "전객")          # 02 6.4 설득 묶음 (R12). 국서 감점은 같은 칸이라 설득으로 셈
CANDS = (None, 0.25, 0.30, 0.35, 0.40, 0.45)                 # None = 상한 없음(11 v1.2.1 사례 그대로)

R_CASES = [
    ("R1 인망 40 권유자, 명성 100 군주, 1회 방문", dict(charm=40, lord_fame=100, visits=1)),
    ("R2 인망 90 권유자, 같은 조건", dict(charm=90, lord_fame=100, visits=1)),
    ("R3 R2 + 설전 완승", dict(charm=90, lord_fame=100, visits=1, debate="ROUT")),
    ("R4 R2 + 설전 우세승", dict(charm=90, lord_fame=100, visits=1, debate="WIN")),
    ("R5 R2 + 설전 완패", dict(charm=90, lord_fame=100, visits=1, debate="ROUT_LOSS")),
    ("R6 은둔 명사, 인망 70, 1회 방문", dict(charm=70, lord_fame=300, visits=1, secluded=True)),
    ("R7 은둔 명사, 인망 70, 3회 방문(삼고)", dict(charm=70, lord_fame=300, visits=3, secluded=True)),
    ("R8 한실 존중 대상, 정통성 0.70", dict(charm=60, lord_fame=500, visits=1, legit=0.70, han=True)),
    ("R9 악명 600 군주, 인망 60 권유자", dict(charm=60, lord_fame=500, visits=1, notor=600)),
    ("R10 타 세력 장수에게 +2등급 제시", dict(charm=60, lord_fame=400, visits=1, rank_gap=2)),
    ("R11 R10 + 예물(재물 기준 1배)", dict(charm=60, lord_fame=400, visits=1, rank_gap=2, gift_ratio=1.0)),
    ("R12 태업 권유(d 0.2), 인망 90", dict(charm=90, lord_fame=100, visits=1, d=0.2)),
]
D_CASES = [
    ("D1 정전, 국서, 우호 0, 조항 +0.10", dict(value=0.10)),
    ("D2 같은 제안, 사절(인망 80)", dict(value=0.10, envoy_charm=80, envoy_fame=200)),
    ("D3 D2 + 담판 설전 우세승 + 전객", dict(value=0.10, envoy_charm=80, envoy_fame=200, debate="WIN", envoy_chief=True)),
    ("D4 동맹, 공동 위협 1.2, 우호 30, 사절 70", dict(value=0.05, goodwill=30, threat=1.2, envoy_charm=70, envoy_fame=150)),
    ("D5 D4 + 파기 2건 · 악명 400", dict(value=0.05, goodwill=30, threat=1.2, envoy_charm=70, envoy_fame=150, broken=2, notor=400)),
    ("D6 종속 요구, 전력 3배, 우호 −20", dict(value=-0.30, goodwill=-20, p_prop=3, p_recv=1, envoy_charm=70, legit_p=0.6, legit_r=0.2)),
    ("D7 원군 요청, 동맹 의무, 우호 50, 국서", dict(value=-0.10, goodwill=50, threat=0.8, duty=True)),
    ("D8 D7 인데 의무 없음", dict(value=-0.10, goodwill=50, threat=0.8)),
    ("D9 혼인 동맹 갱신, 혼인·질자 2건, 우호 40, 사절 60", dict(value=0.05, goodwill=40, bonds=2, envoy_charm=60)),
]


def eff(sway, cap):
    return sway if cap is None else cap * math.tanh(sway / cap)


def split(terms, keys):
    s = sum(v for k, v in terms.items() if k in keys)
    return s, sum(terms.values()) - s


def cases():
    for name, kw in R_CASES:
        yield name, split(J.r02_terms(**kw), SWAY_R02)
    for name, kw in D_CASES:
        yield name, split(J.r12_terms(**kw), SWAY_R12)


def pc(p):
    return f"{p:.0%}"


def main():
    out = ["# v_sway 결과 (12 문서 6.3 G)\n", "## G. 설득 상한 REACT_SWAY_CAP (02 6.4 · 11 D15 · 02 R-02-30)\n",
           f"11 v1.2.1 11.5 · 11.6 사례. 설득 = 인망 · 방문 · 설전 (R02), 사절 인망(국서 감점 포함) · 사절 명성 · 설전 · 전객 (R12). "
           f"그 밖은 내용. τ {TAU}, SELECT_BAND {BAND}. 칸 = 반반(기준 0) 수락 확률, 괄호 = 쉬운 대상(+0.10)\n"]
    hdr = "| 장면 | 설득 | 내용 | " + " | ".join("상한 없음" if c is None else f"상한 {c}" for c in CANDS) + " |"
    out += [hdr, "|" + "---|" * (3 + len(CANDS))]
    allc = list(cases())
    for name, (sw, ct) in allc:
        cells = [f"{pc(J.p_react(ct + eff(sw, c), TAU, BAND))} ({pc(J.p_react(0.10 + ct + eff(sw, c), TAU, BAND))})" for c in CANDS]
        out.append(f"| {name} | {sw:+.2f} | {ct:+.2f} | " + " | ".join(cells) + " |")
    out += ["\n후보별 검사 — 확정 = 수락 확률 100% (기준 효용 차 −0.20 · 0 · +0.10 세 경우를 모두 셈)\n",
            "| 상한 | 설득이 만든 확정 (내용 합 ±0.05 안 장면) | 확정 전체 | 설득 끝까지(설득 +∞)의 최대 가산 | R1 → R2 (권유자 인망 40 → 90) | R2 → R3 (설전 완승) | R6 → R7 (삼고) | R2 → R5 (설전 완패) |",
            "|---|---|---|---|---|---|---|---|"]
    get = {n: v for n, v in allc}
    for c in CANDS:
        only, conf = 0, 0
        for n, (sw, ct) in allc:
            for b in BASES:
                p = J.p_react(b + ct + eff(sw, c), TAU, BAND)
                if p >= 1.0:
                    conf += 1
                    if abs(ct) <= 0.05 + 1e-9:
                        only += 1
        def pr(n):
            sw, ct = get[n]
            return J.p_react(ct + eff(sw, c), TAU, BAND)
        d = lambda a, b: f"{(pr(b) - pr(a)) * 100:+.0f}%p"
        out.append(f"| {'없음' if c is None else c} | {only} | {conf} / {3 * len(allc)} | {'∞' if c is None else f'{c:.2f}'} | "
                   f"{d(R_CASES[0][0], R_CASES[1][0])} | {d(R_CASES[1][0], R_CASES[2][0])} | {d(R_CASES[5][0], R_CASES[6][0])} | {d(R_CASES[1][0], R_CASES[4][0])} |")
    cap = V["REACT_SWAY_CAP"]
    worst = max(0.10 + ct + eff(sw, cap) for n, (sw, ct) in allc if abs(ct) <= 0.05 + 1e-9)
    out.append(f"\n채택 REACT_SWAY_CAP = {cap}: 0 < {cap} < SELECT_BAND {BAND} (02 13.7, K56). 내용이 거의 없는 장면(R1~R5 · R12)을 쉬운 대상(+0.10)에 걸어도 "
               f"효용 차 최대 {worst:.3f} < {BAND} → 설득만으로 확정 없음 ({'통과' if worst < BAND else '위반'})")
    open("out_sway.md", "w", encoding="utf-8").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
