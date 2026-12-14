# 11 v1.2 11.4~11.9 사례 검증 — 인사·외교 가중, 전략 계략, 가로채기, 착복·내응·반란, 정통성, 공적 속도
# 실행: python -X utf8 -I v_judge12.py  → out_judge12.md  (난수 없음: 확률식 손 계산 + 12 v_agent 효용 분포)
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import judge12 as J

HERE = os.path.dirname(os.path.abspath(__file__))
TAU = 0.24   # out_util12.md τ 중앙값


def flip_table():
    """out_util12.md 의 뒤집힘률 표 (w → 비율)"""
    txt = open(os.path.join(HERE, "out_util12.md"), encoding="utf-8").read()
    ws = [float(x) for x in re.search(r"\| w \|(.*)\|", txt).group(1).split("|") if x.strip()]
    fs = [float(x.strip().rstrip("%")) / 100 for x in re.search(r"\| 뒤집힘률 \|(.*)\|", txt).group(1).split("|") if x.strip()]
    return ws, fs


WS, FS = flip_table()


def flip(w):
    w = abs(w)
    if w <= WS[0]: return FS[0] * w / WS[0]
    for (a, fa), (b, fb) in zip(zip(WS, FS), zip(WS[1:], FS[1:])):
        if w <= b: return fa + (fb - fa) * (w - a) / (b - a)
    return FS[-1]


def pc(x): return f"{x:.0%}"


out = ["# 11 v1.2 판정 사례 (`v_judge12.py`)\n", f"반응 판단 τ = {TAU} (12 v_agent 중앙값), 02 6.4 선택 규칙. 기준 효용 차 = 제도 입력을 뺀 나머지(성격·관계·사관 점수)의 수락 − 거절.\n"]

# ---- A. 항 하나의 최대 크기와 뒤집힘률 ----
out.append("## A. 가중 하나가 최대일 때의 크기와 v_agent 판단 뒤집힘률\n")
out.append("| 키 | 최대 입력 | 효용 | 뒤집힘률 | 등급 |")
out.append("|---|---|---|---|---|")
rows = [("PER_W_CHARM", "인망 100", J.PER_W["CHARM"]), ("PER_W_DEBATE", "설전 완승", J.PER_W["DEBATE"]),
        ("PER_W_FAME", "군주 명성 1000", J.PER_W["FAME"]), ("PER_W_RANK", "+4등급 제시", J.PER_W["RANK"]),
        ("PER_W_GIFT", "예물 = 대상 재물 기준", J.PER_W["GIFT"]), ("PER_W_VISIT", "3회 방문", J.PER_W["VISIT"]),
        ("PER_W_SECLUDE", "은둔 중", -J.PER_W["SECLUDE"]), ("PER_W_LEGIT", "정통성 1 · 한실 존중", J.PER_W["LEGIT"]),
        ("PER_W_NOTOR", "악명 1000", -J.PER_W["NOTOR"]), ("PER_W_DEBATE_COUNCIL", "회의 설전 완승", J.PER_W["DEBATE_COUNCIL"]),
        ("PER_W_ESCAPE_FAIL", "탈출 실패 전력", J.PER_W["ESCAPE_FAIL"]),
        ("DIP_W_GOOD", "우호도 100", J.DIP_W["GOOD"]), ("DIP_W_THREAT", "공동 위협 2(상한)", J.DIP_W["THREAT"] * 2),
        ("DIP_W_POWER", "전력 2배 이상 차", J.DIP_W["POWER"] * 0.5), ("DIP_W_ENVOY", "사절 인망 100", J.DIP_W["ENVOY"]),
        ("DIP_W_FAME", "사절 명성 1000", J.DIP_W["FAME"]), ("DIP_W_DEBATE", "담판 설전 완승", J.DIP_W["DEBATE"]),
        ("DIP_W_POST", "전객 보직", J.DIP_W["POST"]), ("DIP_W_LEGIT", "정통성 차 1", J.DIP_W["LEGIT"]),
        ("DIP_W_BOND", "혼인·질자 1건", J.DIP_W["BOND"]), ("DIP_W_NOTOR", "악명 1000", -J.DIP_W["NOTOR"]),
        ("DIP_W_BROKEN", "파기 기록 1건", -J.DIP_W["BROKEN"]), ("DIP_W_DUTY", "원군 의무 있음", J.DIP_W["DUTY"]),
        ("(12) DIP_LETTER_PENALTY", "국서", -J.DIP_LETTER_PENALTY),
        ("(v1.1) DIP_W_ANNEX_PRIDE", "야망·자존 100", -0.50)]
for k, inp, w in rows:
    g = "결정적" if abs(w) >= 0.35 else "큼" if abs(w) >= 0.25 else "보통" if abs(w) >= 0.12 else "작음"
    out.append(f"| `{k}` | {inp} | {w:+.2f} | {pc(flip(w))} | {g} |")
out.append("")

# ---- B. 등용 R02 ----
def r02(base, **kw):
    t = J.r02_terms(**kw)
    s = sum(t.values())
    return s, [J.p_react(base + s, TAU) for base in (-0.20, 0.0, 0.10)]

out.append("## B. 등용 권유 R02 (기준 효용 차 −0.20 어려운 대상 / 0 반반 / +0.10 쉬운 대상)\n")
out.append("| 장면 | 제도 입력 합 | 어려움 | 반반 | 쉬움 |")
out.append("|---|---|---|---|---|")
cases = [
    ("R1 인망 40 권유자, 명성 100 군주, 1회 방문", dict(charm=40, lord_fame=100, visits=1)),
    ("R2 인망 90 권유자, 같은 조건", dict(charm=90, lord_fame=100, visits=1)),
    ("R3 R2 + 설전 완승", dict(charm=90, lord_fame=100, visits=1, debate="ROUT")),
    ("R4 R2 + 설전 우세승", dict(charm=90, lord_fame=100, visits=1, debate="WIN")),
    ("R5 R2 + 설전 완패", dict(charm=90, lord_fame=100, visits=1, debate="ROUT_LOSS")),
    ("R6 은둔 명사, 인망 70, 1회 방문", dict(charm=70, lord_fame=300, visits=1, secluded=True)),
    ("R7 은둔 명사, 인망 70, 3회 방문(삼고)", dict(charm=70, lord_fame=300, visits=3, secluded=True)),
    ("R8 한실 존중 대상, 황제 보호 세력(정통성 0.70)", dict(charm=60, lord_fame=500, visits=1, legit=0.70, han=True)),
    ("R9 악명 600 군주, 인망 60 권유자", dict(charm=60, lord_fame=500, visits=1, notor=600)),
    ("R10 타 세력 장수에게 +2등급 제시", dict(charm=60, lord_fame=400, visits=1, rank_gap=2)),
    ("R11 R10 + 예물(대상 재물 기준의 1배)", dict(charm=60, lord_fame=400, visits=1, rank_gap=2, gift_ratio=1.0)),
    ("R12 태업 권유(d 0.2, 시늉만), 인망 90", dict(charm=90, lord_fame=100, visits=1, d=0.2)),
]
for name, kw in cases:
    s, ps = r02(0, **kw)
    out.append(f"| {name} | {s:+.2f} | " + " | ".join(pc(p) for p in ps) + " |")
out.append("")
out.append("**설전을 걸 만한가** — 등용 판정 직전 설전의 기대 가산 (`PER_W_DEBATE` × Σ P(등급)·등급값, 11 7.8 확률)\n")
out.append("| 능력 관계 (11 7.8) | 완승 | 우세승 | 무승부 | 우세패 | 완패 | 기대 효용 |")
out.append("|---|---|---|---|---|---|---|")
for name, ps in (("책략 90 대 60 (우위)", (0.26, 0.41, 0.27, 0.05, 0.01)),
                 ("책략 70 대 70 (대등)", (0.09, 0.18, 0.46, 0.18, 0.09)),
                 ("책략 60 대 90 (열세)", (0.01, 0.05, 0.27, 0.41, 0.26))):
    ev = J.PER_W["DEBATE"] * sum(p * g for p, g in zip(ps, (1, 0.4, 0, -0.2, -0.5)))
    out.append(f"| {name} | " + " | ".join(pc(p) for p in ps) + f" | {ev:+.3f} |")
out.append("")

# ---- C. 외교 R12 ----
out.append("## C. 외교 제안 R12 (기준 효용 차 = 조항 가치 외 성격·안위 항, −0.20 / 0 / +0.10)\n")
out.append("| 장면 | 제도 입력 합 | 어려움 | 반반 | 쉬움 |")
out.append("|---|---|---|---|---|")
dcases = [
    ("D1 정전 제안, 국서, 우호 0, 조항 가치 +0.10", dict(value=0.10)),
    ("D2 같은 제안, 사절(인망 80)", dict(value=0.10, envoy_charm=80, envoy_fame=200)),
    ("D3 D2 + 담판 설전 우세승 + 전객", dict(value=0.10, envoy_charm=80, envoy_fame=200, debate="WIN", envoy_chief=True)),
    ("D4 동맹, 공동 위협 1.2, 우호 30, 사절 인망 70", dict(value=0.05, goodwill=30, threat=1.2, envoy_charm=70, envoy_fame=150)),
    ("D5 D4 인데 제안 세력이 최근 동맹 파기 2건 · 악명 400", dict(value=0.05, goodwill=30, threat=1.2, envoy_charm=70, envoy_fame=150, broken=2, notor=400)),
    ("D6 종속 요구, 전력 3배, 우호 −20, 정통성 차 +0.4, 조항 가치 −0.30", dict(value=-0.30, goodwill=-20, p_prop=3, p_recv=1, envoy_charm=70, legit_p=0.6, legit_r=0.2)),
    ("D7 원군 요청, 동맹 의무 있음, 우호 50, 국서", dict(value=-0.10, goodwill=50, threat=0.8, duty=True)),
    ("D8 D7 인데 의무 없음", dict(value=-0.10, goodwill=50, threat=0.8)),
    ("D9 혼인 동맹 갱신, 혼인·질자 2건, 우호 40, 사절 인망 60", dict(value=0.05, goodwill=40, bonds=2, envoy_charm=60)),
]
for name, kw in dcases:
    t = J.r12_terms(**kw)
    s = sum(t.values())
    out.append(f"| {name} | {s:+.2f} | " + " | ".join(pc(J.p_react(b + s, TAU)) for b in (-0.20, 0.0, 0.10)) + " |")
out.append("")

# ---- D. 가중 크기 후보 비교 (등용) ----
out.append("## D. 인사·외교 가중 전체 크기 후보 (현행 ×0.5 / ×1 / ×1.5), 등용 '반반' 기준\n")
out.append("| 장면 | ×0.5 | ×1 (확정) | ×1.5 |")
out.append("|---|---|---|---|")
for name, kw in (cases[0], cases[1], cases[2], cases[6], cases[8]):
    t = sum(J.r02_terms(**kw).values())
    out.append(f"| {name} | " + " | ".join(pc(J.p_react(t * m, TAU)) for m in (0.5, 1.0, 1.5)) + " |")
out.append("")

# ---- E. 전략 계략 ----
out.append("## E. 전략 계략 16종 (`scheme_check` STRATEGIC)\n")
out.append("S1 = 책략 75 대 65, 준비 가득, 현지 연고 없음, 방첩 0 · S2 = 책략 55 대 75, 준비 최소, 방첩 1 · S3 = 책략 85 대 70, 준비 가득, 현지 연고, 방첩 2. 발각은 명성 300 · 책략 = 실행자 책략.\n")
out.append("| 종류 | P0 | E0 | 준비(최소~가득) | S1 성공 | S1 발각(성공 시 / 실패 시) | S2 성공 | S2 발각(실패 시) | S3 성공 | S3 발각(성공 시) |")
out.append("|---|---|---|---|---|---|---|---|---|---|")
for k, (P0, E0, pmin, pmax, merit, cost) in J.SCH.items():
    s1 = J.p_scheme(k, 75, 65, prep=pmax)
    s2 = J.p_scheme(k, 55, 75, prep=pmin, ci=1)
    s3 = J.p_scheme(k, 85, 70, prep=pmax, local=True, ci=2)
    if k == "FLUSH":
        e1 = e1f = e2 = e3 = "—"
    else:
        e1, e1f = pc(J.p_expose(k, True, 0, 300, 75)), pc(J.p_expose(k, False, 0, 300, 75))
        e2 = pc(J.p_expose(k, False, 1, 300, 55))
        e3 = pc(J.p_expose(k, True, 2, 300, 85))
    out.append(f"| `{k}` | {P0:.2f} | {E0:.2f} | {pmin}~{pmax}일 | {pc(s1)} | {e1} / {e1f} | {pc(s2)} | {e2} | {pc(s3)} | {e3} |")
out.append("")
out.append("**준비 가중 `SCH_W_PREP` 후보** — 의심의 씨앗, 책략 70 대 70, 방첩 0 (적지 체류 발각은 11 10.1 G1: 진입 30% · 하루 4.5%)\n")
out.append("| 준비 일수 | 체류 누적 발각 (G1 무명) | 성공 (W_PREP 0.10) | 성공 (0.15 확정) | 성공 (0.25) | 체류에 들키지 않고 성공 (0.15, G1) | 같은 값, G3 잠행+미복행 (하루 1.5%) |")
out.append("|---|---|---|---|---|---|---|")
for days in (2, 5, 10, 15):
    stay = 1 - (1 - 0.30 * 0.15) ** days
    vals = []
    for w in (0.10, 0.15, 0.25):
        old = J.SCH_W_PREP; J.SCH_W_PREP = w
        vals.append(J.p_scheme("SOW_DOUBT", 70, 70, prep=days)); J.SCH_W_PREP = old
    stay3 = 1 - (1 - 0.10 * 0.15) ** days
    out.append(f"| {days}일 | {pc(stay)} | " + " | ".join(pc(v) for v in vals) + f" | {pc(vals[1] * (1 - stay))} | {pc(vals[1] * (1 - stay3))} |")
out.append("")
out.append("**창고 불 지르기 계절·대창** — 책략 70 대 70, 준비 7일\n")
out.append("| 계절 | 대창 없음 | 대창 있음 |")
out.append("|---|---|---|")
for s, v in J.SCH_F_SEASON_FIRE.items():
    out.append(f"| {s} | {pc(J.p_scheme('BURN_STORE', 70, 70, prep=7, ctx=v))} | {pc(J.p_scheme('BURN_STORE', 70, 70, prep=7, ctx=v + J.SCH_F_GRANARY))} |")
out.append("")

# ---- F. 서신 가로채기 ----
out.append("## F. 서신 가로채기 (발송 때 한 번 판정)\n")
out.append("| 경로 | NODE 0.02 | NODE 0.03 (확정) | NODE 0.05 |")
out.append("|---|---|---|---|")
paths = [("I1 적 노드 1개", [(0, 0, 0)], False), ("I2 적 노드 3개", [(0, 0, 0)] * 3, False),
         ("I3 적 노드 3개, 그중 하나 방첩 2", [(2, 0, 0), (0, 0, 0), (0, 0, 0)], False),
         ("I4 적 노드 3개, 그중 하나에 길목 검색 장수 1명", [(0, 1, 0), (0, 0, 0), (0, 0, 0)], False),
         ("I5 적 노드 2개, 길목 검색 2명 + 방첩 1 + 시야 노출", [(1, 2, 1), (0, 0, 0)], False),
         ("I6 포위된 성에서 내보냄, 적 노드 1개", [(0, 0, 1)], True),
         ("I7 적 노드 6개 (적지를 가로지르는 국서)", [(0, 0, 0)] * 6, False)]
for name, nodes, bs in paths:
    vals = []
    for v in (0.02, 0.03, 0.05):
        old = J.SCH_ICPT_NODE; J.SCH_ICPT_NODE = v
        vals.append(J.p_icpt(nodes, bs)); J.SCH_ICPT_NODE = old
    out.append(f"| {name} | " + " | ".join(pc(x) for x in vals) + " |")
out.append("")

# ---- G. 착복 · 내응 · 반란 · 사절 은밀 ----
out.append("## G. 착복 발각 · 내응 · 반란 · 사절 은밀 발각\n")
out.append("| 장면 | 한 번 | 1년 누적 |")
out.append("|---|---|---|")
for name, rate, wit, aud in (("K0 착복 5%, 책략 80, 감찰 없음", 0.05, 80, None), ("K1 착복 5%, 책략 60, 감찰 없음 (월 판정만)", 0.05, 60, None),
                             ("K2 착복 15%, 책략 60, 감찰 없음", 0.15, 60, None),
                             ("K3 착복 30%(상한), 책략 60, 감찰 없음", 0.30, 60, None),
                             ("K4 착복 15%, 책략 80", 0.15, 80, None), ("K4b 착복 15%, 책략 40", 0.15, 40, None)):
    p = J.p_skim(rate, wit, aud)
    out.append(f"| {name} | {pc(p)} / 월 | {pc(1 - (1 - p) ** 12)} |")
for name, rate, wit, aud in (("K5 착복 15%, 책략 60, 감찰(행정 80) 순행 1회", 0.15, 60, 80),
                             ("K6 착복 5%, 책략 80, 감찰(행정 60) 순행 1회", 0.05, 80, 60)):
    out.append(f"| {name} | {pc(J.p_skim(rate, wit, aud))} / 순행 | — |")
for name, args in (("C1 내응: 성문 수비 담당, 책략 70 대 수비 지휘관 70, 방첩 0", (1, 70, 70, 0)),
                   ("C2 내응: 보통 장수, 책략 60 대 80, 방첩 1", (0, 60, 80, 1)),
                   ("C3 내응: 태수 본인, 책략 80 대 60, 방첩 0", (1, 80, 60, 0))):
    out.append(f"| {name} | {pc(J.p_collude(*args))} | — |")
for name, args in (("V1 반란: 동조 병력 50%, 태수 지휘·인망 70, 상급자 부재", (0.5, 70, 70, 0, True)),
                   ("V2 반란: 동조 20%, 태수 80, 방첩 1, 상급자 있음", (0.2, 80, 80, 1, False)),
                   ("V3 반란: 동조 80%, 태수 50, 상급자 부재", (0.8, 50, 50, 0, True))):
    out.append(f"| {name} | {pc(J.p_rebel(*args))} | — |")
for name, wit, ci in (("E1 사절 은밀 행동, 책략 80, 방첩 0", 80, 0), ("E2 사절 은밀 행동, 책략 50, 방첩 2", 50, 2)):
    p = J.p_envoy_expose(wit, ci)
    out.append(f"| {name} | {pc(p)} / 회 | 3회 {pc(1 - (1 - p) ** 3)} |")
out.append("")

# ---- H. 정통성 ----
out.append("## H. 정통성 `legit(f)` 전형 세력\n")
out.append("| 세력 모양 | legit | USURPED 출처 0 | USURPED 0.5 (확정) | USURPED 1.0 |")
out.append("|---|---|---|---|---|")
fac = [("L1 거병 직후 두령 (도시 없음)", ("CHIEF", "SELF"), {}),
       ("L2 반란으로 선 두령, 10년 안", ("CHIEF", "SELF"), {"rebel": True}),
       ("L3 자칭 자사 (도시 3)", ("INSPECTOR", "SELF"), {}),
       ("L4 수여받은 주목", ("GOVERNOR_GENERAL", "GRANTED"), {}),
       ("L5 황제를 보호하는 공 (수여, 옛 도읍 1)", ("DUKE", "GRANTED"), {"emperor": True, "capitals": 1}),
       ("L6 자칭 왕, 황실 혈통", ("KING", "SELF"), {"blood": True}),
       ("L7 L6 이 황제가 있는데 칭제", ("EMPEROR", "USURPED"), {"blood": True}),
       ("L8 자칭 자사가 황제가 있는데 칭제", ("EMPEROR", "USURPED"), {}),
       ("L9 자칭 왕 (혈통 없음)", ("KING", "SELF"), {}),
       ("L10 황제가 없을 때 칭제 (자칭)", ("EMPEROR", "SELF"), {"capitals": 2}),
       ("L11 수여받은 왕 + 황제 보호 + 옛 도읍 2 + 혈통 (상한 확인)", ("KING", "GRANTED"), {"emperor": True, "capitals": 2, "blood": True})]
for name, (t, s), kw in fac:
    vals = []
    for u in (0.0, 0.5, 1.0):
        old = J.LEG_SOURCE["USURPED"]; J.LEG_SOURCE["USURPED"] = u
        vals.append(J.legit(t, s, **kw)); J.LEG_SOURCE["USURPED"] = old
    out.append(f"| {name} | {J.legit(t, s, **kw):+.2f} | " + " | ".join(f"{v:+.2f}" for v in vals) + " |")
out.append("")
out.append("정통성이 판정에 주는 크기: 등용(한실 존중 대상) `PER_W_LEGIT × legit`, 외교 `DIP_W_LEGIT × (차)`.\n")
out.append("| 세력 | 등용 가산 (한실 존중 대상) | 외교 가산 (상대 legit 0.15 기준) |")
out.append("|---|---|---|")
for name, (t, s), kw in (fac[0], fac[4], fac[5], fac[6], fac[7]):
    lg = J.legit(t, s, **kw)
    out.append(f"| {name} | {J.PER_W['LEGIT'] * lg:+.2f} | {J.DIP_W['LEGIT'] * (lg - 0.15):+.2f} |")
out.append("")

# ---- I. 공적 속도 ----
TEN = [0, 90, 360, 720, 1080, 1440, 2160, 2880, 3600]
REQ = [0, 100, 350, 800, 1500, 2500, 4000, 6000, 9000]
def years_to(rank, per_year):
    return max(REQ[rank] / per_year, TEN[rank] / 365)
careers = {
    # 연 공적 = 내정 작업 횟수 × 10 × d × (임무 비율 보정) + 임무 보상 + 전투
    "P1 내정관 (내정 작업 연 20회, d 0.85, 임무 70%, 임무 보상 평균 10 × 12건)": 20 * J.merit("DOM", 1, 0.85) * (1 + 0.7 * J.MERIT_ORDER_BONUS) + 10 * 12 * 0.85,
    "P1b 내정관, 성실(d 1.0)·임무 100%": 20 * J.merit("DOM", 1, 1.0, True) + 10 * 20,
    "P2 부대장 (전투 연 4회·평균 9일·승률 60%·이기면 4천 격파, 지면 3천 잃음, 출진 임무 보상 평균 30, 그 밖에 내정 8회)":
        4 * (0.6 * J.merit("BATTLE", J.battle_size(9, 4000), 1, True) + 0.4 * (J.merit("BATTLE", J.battle_size(9, 0, False), 1, True) - J.MERIT_DEFEAT * 3)) + 8 * J.merit("DOM", 1, 0.85) + 4 * 30 * 0.85,
    "P3 부장 (P2 와 같은 전투의 부장, 내정 8회)":
        4 * (0.6 * J.merit("BATTLE", J.battle_size(9, 4000, True, "SUB"), 1, True) + 0.4 * (J.merit("BATTLE", J.battle_size(9, 0, False, "SUB"), 1, True) - J.MERIT_DEFEAT * 1.5)) + 8 * J.merit("DOM", 1, 0.85),
    "P4 사절 (연 5회, 조항 가치 평균 0.3, 성사 60%, 임무 보상 20)": 5 * (0.6 * J.merit("ENVOY", 0.3 / J.MERIT_DIP_NORM, 1, True) + 0.4 * J.MERIT_ENVOY_RETURN + 20),
    "P5 책사 (계략 연 6회, 평균 공적 28, 성공 55%·발각 25%, 임무 보상 20, 실패해도 무사 귀환 2, 그 밖에 내정 8회)": 6 * (0.55 * (0.75 * 28 + 0.25 * 28 * 0.5) * (1 + J.MERIT_ORDER_BONUS) + 0.45 * 2 + 20) + 8 * J.merit("DOM", 1, 0.85),
}
out.append("## I. 공적 속도 — 12 관직 등급표(공적·재직 일수)로 본 승진 시점\n")
out.append("| 경력 | 연 공적 | 1 부위 | 2 교위 | 3 중랑 | 4 편장 | 5 장군 | 6 대장군 |")
out.append("|---|---|---|---|---|---|---|---|")
for name, py in careers.items():
    out.append(f"| {name} | {py:.0f} | " + " | ".join(f"{years_to(r, py):.1f}년" for r in range(1, 7)) + " |")
out.append("")
out.append("**전투 공적 크기 (`battle_size`, 부대장, 임무 출진)**\n")
out.append("| 장면 | size | 공적 |")
out.append("|---|---|---|")
for name, args, extra in (("9일 승리, 4천 격파", (9, 4000, True), 0), ("3일 승리, 1천 격파 (소규모)", (3, 1000, True), 0),
                          ("15일 대승, 1만 격파", (15, 10000, True), 0), ("9일 패배, 3천 잃음", (9, 0, False), -J.MERIT_DEFEAT * 3)):
    s = J.battle_size(*args)
    out.append(f"| {name} | {s:.1f} | {J.merit('BATTLE', s, 1, True) + extra:.0f} |")
out.append("")

text = "\n".join(out) + "\n"
open(os.path.join(HERE, "out_judge12.md"), "w", encoding="utf-8").write(text)
print(text)
