# 평화 병합 · 임무 거부 · 이탈 값 비교 (12 문서 6.4 F2 표 출처) — 실행: python -X utf8 -I sweep_annex.py [시드 수]   (결과: out_annex.md)  [v0.2.2: v0.2.1 근사 자존 식에 고정 — 결과는 v0.2.1 과 같음]
import sys, statistics
sys.path.insert(0, ".")
import v_world as VW

import econ
ALT35 = {"W_DP": {**econ.V["W_DP"], "ALT": 0.35}}          # v0.1 값
NOCAP = {"DIP_ANNEX_LORD_SHARE_MAX": 1.0}                    # 04 v0.2 그대로
ALT = lambda a: {"W_DP": {**econ.V["W_DP"], "ALT": a}}
CASES = [   # (이름, WM 바꿈, V 바꿈, 시작 시드)
    ("v0.1 재현 (병합·거부 끔, W_DP.ALT 0.35)", {"ANNEX_ON": False, "REFUSE_ON": False}, dict(ALT35), 1),
    ("거부만 켬 (병합 끔, ALT 0.35)", {"ANNEX_ON": False}, dict(ALT35), 1),
    ("04 v0.2 그대로: 상한 없음 · 대기 1080일 · 전력비 2.0 (ALT 0.35)", {}, {**ALT35, **NOCAP}, 1),
    ("상한 없음 · 대기 1800일", {}, {**ALT35, **NOCAP, "DIP_ANNEX_MIN_DAYS": 1800}, 1),
    ("상한 없음 · 대기 3600일", {}, {**ALT35, **NOCAP, "DIP_ANNEX_MIN_DAYS": 3600}, 1),
    ("상한 없음 · 전력비 3.0", {}, {**ALT35, **NOCAP, "DIP_ANNEX_POWER_RATIO": 3.0}, 1),
    ("상한 없음 · 제안 확률 0.25 (모델 가정)", {"ANNEX_PROPOSE_P": 0.25}, {**ALT35, **NOCAP}, 1),
    ("상한 0.35 (ALT 0.35)", {}, {**ALT35, "DIP_ANNEX_LORD_SHARE_MAX": 0.35}, 1),
    ("상한 0.25 (ALT 0.35)", {}, dict(ALT35), 1),
    ("상한 0.20 (ALT 0.35)", {}, {**ALT35, "DIP_ANNEX_LORD_SHARE_MAX": 0.20}, 1),
    ("상한 0.15 (ALT 0.35)", {}, {**ALT35, "DIP_ANNEX_LORD_SHARE_MAX": 0.15}, 1),
    ("상한 0.25 · ALT 0.40", {}, ALT(0.40), 1),
    ("**채택: 상한 0.25 · ALT 0.45**", {}, {}, 1),
    ("상한 0.20 · ALT 0.45", {}, {"DIP_ANNEX_LORD_SHARE_MAX": 0.20}, 1),
    ("상한 0.25 · ALT 0.55", {}, ALT(0.55), 1),
    ("채택값 · 거부 끔", {"REFUSE_ON": False}, {}, 1),
    ("채택값 · 병합 끔", {"ANNEX_ON": False}, {}, 1),
    ("채택값 · 다른 시드 21~40", {}, {}, 21),
]

def summ(ws):
    n = len(ws)
    i30 = [w.k["indep"][30] if w.k["factions"][30] else 1 for w in ws]
    i60 = [w.k["indep"][60] if w.k["factions"][60] else 1 for w in ws]
    i99 = [w.k["indep"][99] if w.k["factions"][99] else 1 for w in ws]
    u60 = sum(1 for w in ws if w.unified is not None and w.unified < 60)
    first = min((w.unified for w in ws if w.unified is not None), default=None)
    ch = [sum(w.k["changes"][:(w.unified or 100)]) / max(1, (w.unified or 100)) for w in ws]
    st = sum(sum(1 for s in range(0, (w.unified or 100) - 4, 5) if sum(w.k["changes"][s:s + 5]) == 0) for w in ws)
    dfr = [sum(w.k["defect"][:100]) / 100 / max(1, statistics.mean(w.k["affiliated"][1:100])) for w in ws]
    ann = [sum(w.k["annex"]) for w in ws]
    od = sum(sum(w.k["ord_dom"]) for w in ws); rd = sum(sum(w.k["ref_dom"]) for w in ws)
    oc = sum(sum(w.k["ord_camp"]) for w in ws); rc = sum(sum(w.k["ref_camp"]) for w in ws)
    return (f"{statistics.median(i30):.0f} | {statistics.median(i60):.0f} ({VW.pct(i60, .25)}~{VW.pct(i60, .75)}) | {sum(1 for x in i60 if 3 <= x <= 5)}/{n} | "
            f"{statistics.median(i99):.0f} | {u60}/{n} | {first if first is not None else '—'} | {statistics.median(ch):.1f} | {st} | "
            f"{statistics.median(dfr):.2%} | {statistics.median(ann):.0f} | {rd / max(1, od):.1%} · {rc / max(1, oc):.0%}")


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    out = ["# 평화 병합 · 임무 거부 비교 (v_world, 시드 %d개)\n\n## F2. 병합 · 거부 · 이탈 값 비교\n\n시드 1~n (마지막 행만 21~40). 상한 = DIP_ANNEX_LORD_SHARE_MAX(7.1 P13), ALT = W_DP.ALT. 값 이름이 없는 칸은 채택값(상한 0.25 · ALT 0.45 · 대기 1080일 · 전력비 2.0)\n" % n,
           "| 경우 | 30년 독립(중앙) | 60년 독립 중앙 (25%~75%) | 60년 3~5 시드 | 100년 독립(중앙) | 60년 안 통일 | 가장 이른 통일 | 소유 변경/년 | 정체 5년 구간 | 출분/년 중앙 | 병합 수(중앙) | 거부율 내정 · 출진 |",
           "|" + "---|" * 12]
    for name, wm, v, st in CASES:
        ws = VW.run_many(n, {**VW.VARIANTS["pridemodel"], **wm}, v, start=st)   # v0.2.2: F2 는 v0.2 판단 기록이라 v0.2.1 근사 자존 식에 고정
        out.append(f"| {name} | {summ(ws)} |")
        print(out[-1], flush=True)
    open("out_annex.md", "w", encoding="utf-8").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
