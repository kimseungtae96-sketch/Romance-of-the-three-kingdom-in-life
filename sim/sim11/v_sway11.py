# 11 v1.2.2 — 12 N16 · 02 R-02-30: REACT_SWAY_CAP 0.35 로 11.5 · 11.6 사례 다시 계산 + 삼고(은둔 명사) 구조 후보 비교
# 실행: python -X utf8 -I v_sway11.py  → out_sway11.md  (난수 없음: 02 6.4 반응 판단 손 계산)
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import judge12 as J

TAU, BAND = 0.24, 0.5
BASES = (-0.20, 0.0, 0.10)
CAP = J.REACT_SWAY_CAP
RELIEF, VMULT = J.SECLUDE_RELIEF_02, J.SECLUDE_VISIT_MULT_02

# 장면 입력은 v_judge12.py · 12 v_sway.py 와 같다
R_CASES = [
    ("R1 인망 40 권유자, 명성 100 군주, 1회 방문", dict(charm=40, lord_fame=100, visits=1)),
    ("R2 인망 90 권유자, 같은 조건", dict(charm=90, lord_fame=100, visits=1)),
    ("R3 R2 + 설전 완승", dict(charm=90, lord_fame=100, visits=1, debate="ROUT")),
    ("R4 R2 + 설전 우세승", dict(charm=90, lord_fame=100, visits=1, debate="WIN")),
    ("R5 R2 + 설전 완패", dict(charm=90, lord_fame=100, visits=1, debate="ROUT_LOSS")),
    ("R6 은둔 명사, 인망 70, 1회 방문", dict(charm=70, lord_fame=300, visits=1, secluded=True)),
    ("R6b 은둔 명사, 인망 70, 2회 방문", dict(charm=70, lord_fame=300, visits=2, secluded=True)),
    ("R7 은둔 명사, 인망 70, 3회 방문(삼고)", dict(charm=70, lord_fame=300, visits=3, secluded=True)),
    ("R8 한실 존중 대상, 황제를 보호하는 세력(정통성 0.70)", dict(charm=60, lord_fame=500, visits=1, legit=0.70, han=True)),
    ("R9 악명 600 군주, 인망 60 권유자", dict(charm=60, lord_fame=500, visits=1, notor=600)),
    ("R10 타 세력 장수에게 +2등급 제시", dict(charm=60, lord_fame=400, visits=1, rank_gap=2)),
    ("R11 R10 + 예물(재물 기준의 1배)", dict(charm=60, lord_fame=400, visits=1, rank_gap=2, gift_ratio=1.0)),
    ("R12 태업 권유(d 0.2, 시늉만), 인망 90", dict(charm=90, lord_fame=100, visits=1, d=0.2)),
]
D_CASES = [
    ("D1 정전 제안, 국서, 우호 0, 조항 가치 +0.10", dict(value=0.10)),
    ("D2 같은 제안, 사절(인망 80)", dict(value=0.10, envoy_charm=80, envoy_fame=200)),
    ("D3 D2 + 담판 설전 우세승 + 전객", dict(value=0.10, envoy_charm=80, envoy_fame=200, debate="WIN", envoy_chief=True)),
    ("D4 동맹, 공동 위협 1.2, 우호 30, 사절 인망 70", dict(value=0.05, goodwill=30, threat=1.2, envoy_charm=70, envoy_fame=150)),
    ("D5 D4인데 제안 세력이 최근 동맹 파기 2건 · 악명 400", dict(value=0.05, goodwill=30, threat=1.2, envoy_charm=70, envoy_fame=150, broken=2, notor=400)),
    ("D6 종속 요구, 전력 3배, 우호 −20, 정통성 차 +0.4, 조항 가치 −0.30", dict(value=-0.30, goodwill=-20, p_prop=3, p_recv=1, envoy_charm=70, legit_p=0.6, legit_r=0.2)),
    ("D7 원군 요청, 동맹 의무 있음, 우호 50, 국서", dict(value=-0.10, goodwill=50, threat=0.8, duty=True)),
    ("D8 D7인데 의무 없음", dict(value=-0.10, goodwill=50, threat=0.8)),
    ("D9 혼인 동맹 갱신, 혼인·질자 2건, 우호 40, 사절 인망 60", dict(value=0.05, goodwill=40, bonds=2, envoy_charm=60)),
]


def pc(x): return f"{x:.0%}"


def p(base, add): return J.p_react(base + add, TAU, BAND)


def r02_add(kw, cap=CAP, relief=0.0, mult=None, visit_content=False, scale=1.0):
    t = J.r02_terms(relief=relief, seclude_mult=mult, **kw)
    if scale != 1.0:
        t = {k: v * scale for k, v in t.items()}
    keys = tuple(k for k in J.SWAY_R02 if not (visit_content and k == "방문"))
    return J.react_add(t, keys, cap), J.sway_split(t, keys)


def r12_add(kw, cap=CAP, scale=1.0):
    t = J.r12_terms(**kw)
    if scale != 1.0:
        t = {k: v * scale for k, v in t.items()}
    return J.react_add(t, J.SWAY_R12, cap), J.sway_split(t, J.SWAY_R12)


out = ["# 11 v1.2.2 설득 상한 재계산 (`v_sway11.py`)\n",
       f"02 6.4 반응 판단: 설득 묶음은 `REACT_SWAY_CAP · tanh(sway / REACT_SWAY_CAP)`(12 v0.2.4 값 {CAP}), 내용 묶음은 그대로. τ {TAU}, SELECT_BAND {BAND}. "
       "설득 = 인망 · 방문 · 설전(R02), 사절 인망(국서 감점 포함) · 사절 명성 · 설전 · 전객(R12). 장면 입력은 `v_judge12.py` 와 같다.\n"]

# ---- A. 11.5 등용 ----
out += ["## A. 11.5 등용 사례 — 상한 0.35 + 은둔 방문 구조(02 v0.4.3, C의 S3) (v1.2.1 = 상한 없음 · 옛 구조)\n",
        "| 장면 | 설득 | 내용 | 실제 가산 | 어려운 대상 | 반반 | 쉬운 대상 | v1.2.1 반반 |", "|---|---|---|---|---|---|---|---|"]
for name, kw in R_CASES:
    add, (sw, ct) = r02_add(kw, relief=RELIEF, mult=VMULT)
    old, _ = r02_add(kw, cap=None)
    out.append(f"| {name} | {sw:+.2f} | {ct:+.2f} | {add:+.2f} | " + " | ".join(pc(p(b, add)) for b in BASES) + f" | {pc(p(0, old))} |")
out.append("")

# ---- A2. 11.6 외교 ----
out += ["## A2. 11.6 외교 사례 — 상한 0.35\n",
        "| 장면 | 설득 | 내용 | 실제 가산 | 어려움 | 반반 | 쉬움 | v1.2.1 반반 |", "|---|---|---|---|---|---|---|---|"]
for name, kw in D_CASES:
    add, (sw, ct) = r12_add(kw)
    old, _ = r12_add(kw, cap=None)
    out.append(f"| {name} | {sw:+.2f} | {ct:+.2f} | {add:+.2f} | " + " | ".join(pc(p(b, add)) for b in BASES) + f" | {pc(p(0, old))} |")
out.append("")

# ---- B. 가중 전체 크기 (상한 아래) ----
out += ["## B. 가중 전체 크기 ×0.5 / ×1 / ×1.5 — 상한 0.35 아래, 반반 대상\n",
        "| 장면 | ×0.5 | ×1 | ×1.5 |", "|---|---|---|---|"]
for i in (0, 1, 2, 7, 9):
    name, kw = R_CASES[i]
    out.append(f"| {name} | " + " | ".join(pc(p(0, r02_add(kw, scale=s, relief=RELIEF, mult=VMULT)[0])) for s in (0.5, 1.0, 1.5)) + " |")
out.append("")

# ---- C. 삼고 구조 후보 ----
SECL = lambda charm, v, **e: dict(charm=charm, lord_fame=300, visits=v, secluded=True, **e)
CANDS = [
    ("S0 현행 구조(상한만)", dict()),
    ("S1a 은둔 감점 방문 완화 0.50", dict(relief=0.50)),
    ("S1b 은둔 감점 방문 완화 0.75", dict(relief=0.75)),
    ("S1c 은둔 감점 방문 완화 1.00", dict(relief=1.00)),
    ("S1b′ 완화 0.75 + 은둔 방문 배율 1.0", dict(relief=0.75, mult=1.0)),
    ("S2 방문을 내용 묶음으로(02 표 변경)", dict(visit_content=True)),
    ("S3 02 v0.4.3 안: 방문은 은둔 감점 해소로만(완화 1.0, 방문 설득 0)", dict(relief=1.00, mult=0.0)),
    ("S3a 02 구조 + 완화 0.75", dict(relief=0.75, mult=0.0)),
]
out += ["## C. 은둔 명사 삼고 — 구조 후보 (12 N16)\n",
        "반반 대상(기준 0) 수락 확률. 괄호 = 어려운 대상(−0.20). 인망 70, 군주 명성 300(R6·R7 조건). "
        "‘비은둔 3회’ = 같은 권유자가 은둔하지 않은 재야를 세 번 찾아간 경우(S1 계열은 은둔 항만 바꾸므로 비은둔 장면은 현행과 같다).\n",
        "| 후보 | 1회(R6) | 2회 | 3회(R7) | 삼고 이득 | 인망 40 · 3회 | 인망 90 · 3회 | 3회 + 설전 완승 | 비은둔 3회 | 설득만으로 확정 |",
        "|---|---|---|---|---|---|---|---|---|---|"]
res = {}
for cname, ck in CANDS:
    def pr(base, kw):
        return p(base, r02_add(kw, **ck)[0])
    r1, r2, r3 = (pr(0, SECL(70, v)) for v in (1, 2, 3))
    h1, h3 = pr(-0.2, SECL(70, 1)), pr(-0.2, SECL(70, 3))
    lo, hi = pr(0, SECL(40, 3)), pr(0, SECL(90, 3))
    deb = pr(0, SECL(70, 3, debate="ROUT"))
    vc = ck.get("visit_content", False)
    nons = p(0, r02_add(dict(charm=70, lord_fame=300, visits=3), visit_content=vc)[0])
    conf = 0
    for _, kw in R_CASES:
        add, (sw, ct) = r02_add(kw, **ck)
        if abs(ct) <= 0.05 + 1e-9 and any(p(b, add) >= 1.0 for b in BASES):
            conf += 1
    res[cname] = (r1, r3)
    out.append(f"| {cname} | {pc(r1)} ({pc(h1)}) | {pc(r2)} | {pc(r3)} ({pc(h3)}) | {(r3 - r1) * 100:+.0f}%p | {pc(lo)} | {pc(hi)} | {pc(deb)} | {pc(nons)} | {conf} |")
out.append("")
out.append("판정 기준(11.5 v1.2 의도): ① 1회 방문은 반반 근처(45~55%) ② 삼고는 75~80%, 이득 +20%p 이상 ③ 설득만으로 확정 0(02 A21) "
           "④ 은둔 명사가 같은 정성의 비은둔 재야보다 쉬워지지 않는다(3회 ≤ 비은둔 3회) ⑤ 비은둔 장면은 바뀌지 않는다.\n")
for cname, (r1, r3) in res.items():
    ok = [0.45 <= r1 <= 0.55, 0.75 <= r3 <= 0.80 and r3 - r1 >= 0.20, 0.70 <= r3 <= 0.80 and r3 - r1 >= 0.20]
    out.append(f"- {cname}: ① {'○' if ok[0] else '×'} ② {'○' if ok[1] else '×'} (②를 70~80%로 넓히면 {'○' if ok[2] else '×'})")
out.append("")

# 채택 후보로 11.5 R6 · R7
out += [f"## D. 채택(S3 = 02 v0.4.3 안, 완화 {RELIEF} · 은둔 대상 방문 설득 {VMULT}) 뒤 11.5 은둔 행\n", "| 장면 | 실제 가산 | 어려운 대상 | 반반 | 쉬운 대상 |", "|---|---|---|---|---|"]
for name, kw in (R_CASES[5], ("R6b 은둔 명사, 인망 70, 2회 방문", SECL(70, 2)), R_CASES[6]):
    add = r02_add(kw, relief=RELIEF, mult=VMULT)[0]
    out.append(f"| {name} | {add:+.2f} | " + " | ".join(pc(p(b, add)) for b in BASES) + " |")
out.append("")

text = "\n".join(out) + "\n"
open(os.path.join(HERE, "out_sway11.md"), "w", encoding="utf-8").write(text)
print(text)
