# 11 v1.2.1 11.10 — 05 C21: 전투 참가 밖 사건(포획·일기토·설전·후미 엄호·선봉 입성·구원 난입)의 공적 크기
# 실행: python -X utf8 -I v_c21.py  → out_c21.md
# 공적 = MERIT_BASE[BATTLE](10) × evt_size × m(d) × (임무면 1.2). evt_size 는 battle_size 와 같은 단위.
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import judge12 as J

TEN = [0, 90, 360, 720, 1080, 1440, 2160, 2880, 3600]      # 12 관직 등급표 PER_TENURE
REQ = [0, 100, 350, 800, 1500, 2500, 4000, 6000, 9000]     # 12 관직 등급표 PER_MERIT_REQ


def years_to(rank, per_year):
    return max(REQ[rank] / per_year, TEN[rank] / 365)


# 후보: 사건별 기본 크기 (battle_size 단위)
CANDS = {
    "A 작게": {"CAPTURE": 1.0, "CAPTURE_RANK": 0.125, "DUEL": 1.5, "DEBATE": 1.0, "REARGUARD": 2.5, "VANGUARD": 2.5, "RESCUE": 1.5},
    "B 중간": {"CAPTURE": 2.0, "CAPTURE_RANK": 0.25, "DUEL": 3.0, "DEBATE": 2.0, "REARGUARD": 5.0, "VANGUARD": 5.0, "RESCUE": 3.0},
    "C 크게": {"CAPTURE": 4.0, "CAPTURE_RANK": 0.5, "DUEL": 6.0, "DEBATE": 4.0, "REARGUARD": 10.0, "VANGUARD": 10.0, "RESCUE": 6.0},
}
CAPS = {"상한 없음": None, "상한 4": 4.0, "상한 6": 6.0, "상한 8": 8.0}
DUEL_END = {"KILL": 1.0, "CAPTURE": 1.0, "SPARE": 1.0, "FLED": 0.5}       # 05 7.6 결말
DEBATE_GRADE = {"ROUT": 1.0, "WIN": 0.5}                                 # 05 8.6


def evt_size(c, kind, **kw):
    if kind == "CAPTURE":
        return c["CAPTURE"] + c["CAPTURE_RANK"] * kw.get("rank", 0)
    if kind == "DUEL":
        ratio = min(1.5, max(0.5, kw.get("opp_valor", 70) / kw.get("my_valor", 70)))
        return c["DUEL"] * ratio * DUEL_END[kw.get("end", "CAPTURE")]
    if kind == "DEBATE":
        return c["DEBATE"] * DEBATE_GRADE[kw.get("grade", "ROUT")]
    return c[kind]


def capped(sizes, cap):
    s = sum(sizes)
    return s if cap is None else min(s, cap)


def m(size, order=True):
    return J.merit("BATTLE", size, 1.0, order)


def grade(x):
    return "S" if x < J.MERIT_GRADE[0] else "M" if x < J.MERIT_GRADE[1] else "L"


out = ["# 05 C21 — 전투 참가 밖 사건의 공적 크기 (`v_c21.py`)\n",
       "공적 = `MERIT_BASE[BATTLE]`(10) × 사건 크기 × m(d) × (임무면 1.2). 아래 공적은 모두 임무 출진·d = 1. 비교 기준: 11.10 전투 공적 9일 승리·4천 격파 = 102, 3일 소규모 승리 = 30.\n"]

# ---- T1 한 번의 크기와 07 rv_order_done 등급 ----
scenes = [
    ("적장 포획 — 무관 종사(등급 0)", "CAPTURE", {"rank": 0}),
    ("적장 포획 — 편장(등급 4)", "CAPTURE", {"rank": 4}),
    ("적장 포획 — 적 군주(등급 8로 셈)", "CAPTURE", {"rank": 8}),
    ("일기토 승리 — 대등 상대 사로잡음", "DUEL", {"opp_valor": 80, "my_valor": 80, "end": "CAPTURE"}),
    ("일기토 승리 — 강한 상대(무용 90 대 75)", "DUEL", {"opp_valor": 90, "my_valor": 75, "end": "KILL"}),
    ("일기토 승리 — 약한 상대(60 대 90), 상대 물러남", "DUEL", {"opp_valor": 60, "my_valor": 90, "end": "FLED"}),
    ("전장 설전 완승", "DEBATE", {"grade": "ROUT"}),
    ("전장 설전 우세승", "DEBATE", {"grade": "WIN"}),
    ("후미 엄호 생존", "REARGUARD", {}),
    ("선봉 입성", "VANGUARD", {}),
    ("구원 난입", "RESCUE", {}),
]
out.append("## T1 사건 한 번의 공적과 07 `rv_order_done` 등급 (S < 20 ≤ M < 50 ≤ L)\n")
out.append("05 10장의 의도: 후미 엄호·선봉 입성은 \"○ 큼\" → L, 나머지 ○ → M 근처.\n")
out.append("| 장면 | " + " | ".join(CANDS) + " |")
out.append("|---|" + "---|" * len(CANDS))
for name, kind, kw in scenes:
    cells = []
    for c in CANDS.values():
        v = m(evt_size(c, kind, **kw))
        cells.append(f"{v:.0f} ({grade(v)})")
    out.append(f"| {name} | " + " | ".join(cells) + " |")
out.append("")

# ---- T2 결투 몰아 받기: 9일 전투에서 무용 90 맹장이 매일 결투(하루 1회 제한)로 이긴 경우 ----
out.append("## T2 한 전투에서 사건 공적 몰아 받기 — 9일 전투, 매일 결투 승리(무용 90 대 70, 사로잡음)\n")
out.append("전투 공적 자체(9일 승리·4천 격파)는 102. 사건 공적이 전투 공적을 넘으면 \"싸움보다 결투\"가 된다.\n")
out.append("| 후보 \\ 전투당 사건 상한 | " + " | ".join(CAPS) + " |")
out.append("|---|" + "---|" * len(CAPS))
for cn, c in CANDS.items():
    one = evt_size(c, "DUEL", opp_valor=70, my_valor=90, end="CAPTURE")
    cells = [f"{m(capped([one] * 9, cap)):.0f}" for cap in CAPS.values()]
    out.append(f"| {cn} | " + " | ".join(cells) + " |")
out.append("")

# ---- T3 경력별 연 공적과 승진 ----
# 11.10 기준 경력(전투 연 4회·9일·승률 60%) 위에 사건 빈도를 얹는다. 빈도는 가정(14장 V18).
base_lead = 4 * (0.6 * m(J.battle_size(9, 4000)) + 0.4 * (m(J.battle_size(9, 0, False)) - J.MERIT_DEFEAT * 3)) + 8 * J.merit("DOM", 1, 0.85) + 4 * 30 * 0.85
base_sub = 4 * (0.6 * m(J.battle_size(9, 4000, True, "SUB")) + 0.4 * (m(J.battle_size(9, 0, False, "SUB")) - J.MERIT_DEFEAT * 1.5)) + 8 * J.merit("DOM", 1, 0.85)
# 전투 1회당 사건 기대 횟수 (가정). 포획: 이긴 전투에서 상대 부대장 궤멸 29% × 포획 33% ≈ 0.10 (11 5.6) + 부장 몫 0.10
CAREERS = {
    "부대장 보통": (base_lead, [("CAPTURE", 0.6 * 0.20, {"rank": 2}), ("DUEL", 0.10, {"end": "CAPTURE"})]),
    "부대장 맹장 (결투를 자주 받고 이김)": (base_lead, [("CAPTURE", 0.6 * 0.20, {"rank": 2}), ("DUEL", 1.5, {"opp_valor": 70, "my_valor": 90, "end": "CAPTURE"})]),
    "부장 보통": (base_sub, [("DUEL", 0.05, {"end": "CAPTURE"})]),
    "부장 활약형 (후미 0.25 · 구원 0.25 · 선봉 0.1 /전투)": (base_sub, [("REARGUARD", 0.25, {}), ("RESCUE", 0.25, {}), ("VANGUARD", 0.10, {}), ("DUEL", 0.05, {"end": "CAPTURE"})]),
    "부장 책사 (설전 0.5/전투, 완승 40%)": (base_sub, [("DEBATE", 0.5 * 0.4, {"grade": "ROUT"}), ("DEBATE", 0.5 * 0.6, {"grade": "WIN"})]),
}
BATTLES = 4
out.append("## T3 경력별 연 공적과 편장(4등급) 도달 — 11.10 경력 + 사건(전투 연 4회, 사건 빈도는 가정)\n")
out.append("맹장 행의 결투 1.5회/전투는 한 전투 안 몰아 받기(T2 상한)를 적용한 뒤의 값이다.\n")
for capn in ("상한 없음", "상한 6"):
    cap = CAPS[capn]
    out.append(f"### 전투당 사건 {capn}\n")
    out.append("| 경력 | 사건 없음 (v1.2) | " + " | ".join(CANDS) + " |")
    out.append("|---|---|" + "---|" * len(CANDS))
    for name, (base, evts) in CAREERS.items():
        cells = [f"{base:.0f} · {years_to(4, base):.1f}년"]
        for c in CANDS.values():
            per_battle = capped([f * evt_size(c, k, **kw) for k, f, kw in evts], cap)
            # 기대값 근사: 상한은 전투당 기대 크기에 걸지 않고 몰아 받는 맹장 행(최대 1.5회 × 크기)에만 의미가 있다
            if cap is not None and "맹장" in name:
                one = evt_size(c, "DUEL", opp_valor=70, my_valor=90, end="CAPTURE")
                per_battle = min(1.5 * one, cap) + 0.6 * 0.20 * evt_size(c, "CAPTURE", rank=2)
            y = base + BATTLES * m(per_battle)
            cells.append(f"{y:.0f} · {years_to(4, y):.1f}년")
        out.append(f"| {name} | " + " | ".join(cells) + " |")
    out.append("")

# ---- T4 사건 공적이 전투 경력 연 공적에서 차지하는 몫 ----
out.append("## T4 사건 공적의 몫 (연 공적 중 사건 몫, 상한 6)\n")
out.append("| 경력 | " + " | ".join(CANDS) + " |")
out.append("|---|" + "---|" * len(CANDS))
for name, (base, evts) in CAREERS.items():
    cells = []
    for c in CANDS.values():
        per_battle = sum(f * evt_size(c, k, **kw) for k, f, kw in evts)
        if "맹장" in name:
            one = evt_size(c, "DUEL", opp_valor=70, my_valor=90, end="CAPTURE")
            per_battle = min(1.5 * one, 6.0) + 0.6 * 0.20 * evt_size(c, "CAPTURE", rank=2)
        ev = BATTLES * m(per_battle)
        cells.append(f"{ev / (base + ev):.0%}")
    out.append(f"| {name} | " + " | ".join(cells) + " |")
out.append("")

text = "\n".join(out) + "\n"
open(os.path.join(HERE, "out_c21.md"), "w", encoding="utf-8").write(text)
print(text)

# ---- T5 (05 v0.3.2 C21 추가 질문) 전술 건의 채택 + 그날 승리 — BATTLE 사건 ADVICE 로 볼지, 04 COUNCIL 몫으로 볼지 ----
# 부장 책사: 9일 전투에서 건의가 채택되고 그날 이긴 날 3일(가정). COUNCIL 안 = 04 5.6 MERIT_PROPOSAL_SHARE 0.20 × 부대장 전투 공적
lead_battle = 0.6 * m(J.battle_size(9, 4000)) + 0.4 * (m(J.battle_size(9, 0, False)) - J.MERIT_DEFEAT * 3)
adv = {"ADVICE 0.25/일": 3 * m(0.25), "ADVICE 0.5/일": 3 * m(0.5), "ADVICE 1.0/일": 3 * m(1.0),
       "COUNCIL 안 (부대장 전투 공적 × 0.20, 전투당 1회)": J.MERIT_PROPOSAL_SHARE * lead_battle}
out2 = ["## T5 전술 건의 채택 + 승리 (부장 책사, 9일 전투 중 채택·승리 3일 — 가정, 전투 연 4회)\n",
        "| 안 | 전투 1회 공적 | 연 공적 | 편장까지 |", "|---|---|---|---|"]
out2.append(f"| 건의 공적 없음 (부장 보통) | 0 | {base_sub:.0f} | {years_to(4, base_sub):.1f}년 |")
for k, v in adv.items():
    y = base_sub + BATTLES * v
    out2.append(f"| {k} | {v:.0f} | {y:.0f} | {years_to(4, y):.1f}년 |")
out2.append(f"| (비교) 부장 활약형, B 중간 | — | 323 | 4.6년 |")
text2 = "\n".join(out2) + "\n"
open(os.path.join(HERE, "out_c21.md"), "a", encoding="utf-8").write("\n" + text2)
print(text2)
