# 세계 흐름 민감도 — 12 문서 6.6 표의 출처
# 실행: python -X utf8 -I v_sens.py [시드 수]   (결과: out_sens.md)
# 한 번에 값 하나만 바꾸고 v_world 를 같은 시드로 돌려 KPI 를 비교한다.
import sys, copy, statistics
sys.path.insert(0, ".")
import v_world as W
from econ import V

CASES = [
    ("기준값", {}, {}),
    ("출진 승률 문턱 EXPAND 0.55 → 0.45", {"T_CAMPAIGN_PWIN": {"EXPAND": 0.45}}, {}),
    ("출진 승률 문턱 EXPAND 0.55 → 0.65", {"T_CAMPAIGN_PWIN": {"EXPAND": 0.65}}, {}),
    ("병력 금 유지비 EC_TROOP_GOLD 0.03 → 0.06", {"EC_TROOP_GOLD": 0.06}, {}),
    ("병력 군량 상한 DOM_TROOP_FOOD_CAP 0.70 → 0.90", {"DOM_TROOP_FOOD_CAP": 0.90}, {}),
    ("원거리 충성 W_L_INST.FAR 8 → 0", {"W_L_INST": {"FAR": 0}}, {}),
    ("원거리 충성 W_L_INST.FAR 8 → 16", {"W_L_INST": {"FAR": 16}}, {}),
    ("군단 상한 PER_CORPS_MAX 도시 10개당 → 6개당", {"PER_CORPS_MAX": {"CITIES_PER_CORPS": 6}}, {}),
    ("복속 없음 (모델 가정 VASSAL_P 0)", {}, {"VASSAL_P": 0.0}),
    ("포위(굶기기) 없음 (모델 가정 BLOCKADE_P 0)", {}, {"BLOCKADE_P": 0.0}),
    ("평화 병합 없음 (ANNEX_ON 끔)", {}, {"ANNEX_ON": False}),
    ("임무 거부 없음 (REFUSE_ON 끔)", {}, {"REFUSE_ON": False}),
    ("거부 처벌 W_REF_PUN 0.8 → 0.6", {"W_REF_PUN": 0.6}, {}),
]


def apply(dst, patch):
    old = {}
    for k, v in patch.items():
        old[k] = copy.deepcopy(dst[k])
        if isinstance(v, dict):
            dst[k] = dict(dst[k])
            dst[k].update(v)
        else:
            dst[k] = v
    return old


def kpi(worlds):
    n = len(worlds)
    ind = lambda y: statistics.median(w.k["indep"][y] for w in worlds)
    uni60 = sum(1 for w in worlds if w.unified is not None and w.unified < 60)
    uni100 = sum(1 for w in worlds if w.unified is not None)
    ch = statistics.median(sum(w.k["changes"][:(w.unified or 100)]) / max(1, (w.unified or 100)) for w in worlds)
    pop = statistics.median(w.k["pop"][99] for w in worlds)
    gold = statistics.median(w.k["gold"][99] for w in worlds)
    sec = statistics.median(sum(w.k["secede"]) for w in worlds)
    return [f"{ind(30):.0f}", f"{ind(60):.0f}", f"{ind(99):.0f}", f"{uni60}/{n}", f"{uni100}/{n}", f"{ch:.1f}", f"{pop:.2f}", f"{gold:,.0f}", f"{sec:.0f}"]


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    out = ["# v_sens 결과 (12 문서 6.6)\n", f"시드 {n}개(1~{n}), 한 번에 값 하나만 바꿈\n",
           "| 경우 | 독립 세력 30년 | 60년 | 99년 | 60년 안 통일 | 100년 안 통일 | 소유 변경/년 | 인구/시작 99년 | 금/도시 99년 | 독립(자립) 수 |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for name, pv, pw in CASES:
        ov, ow = apply(V, pv), apply(W.WM, pw)
        full_v = {k: V[k] for k in pv}          # 묶음 키는 합친 값 전체를 작업 프로세스로 넘긴다
        full_w = {k: W.WM[k] for k in pw}
        V.update(ov)
        W.WM.update(ow)
        worlds = W.run_many(n, full_w, full_v)
        out.append(f"| {name} | " + " | ".join(kpi(worlds)) + " |")
        print(out[-1], flush=True)
    open("out_sens.md", "w", encoding="utf-8").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
