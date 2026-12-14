# v0.2.2 모델과 v0.2.3 모델의 80시드 비교 (12 문서 6.4 F6 표 출처, v0.2.3) — 실행: python -X utf8 -I seeds80.py   (결과: out_seeds80.md)
# 40시드 차이(G5 6/40 → 9/40)가 시드 흔들림인지 보려고 시드 1~80 으로 늘렸다
import sys, statistics, math, json
sys.path.insert(0, ".")
import v_world as VW
import econ

CASES = [("v0.2.2 모델", VW.VARIANTS["v022"]), ("D12 만 (수락 σ)", {"FICT_DEBUT": "model"}),
         ("D13 만 (가상 인물 11 등장값)", {"ANNEX_ACC_FORM": "add"}), ("**v0.2.3 모델 (D12 + D13)**", {}),
         ("후보 (R11): v0.2.3 모델 · 군단 상한 도시 6개당", {}, {"PER_CORPS_MAX": {**econ.V["PER_CORPS_MAX"], "CITIES_PER_CORPS": 6}})]


def dump_k(name, ws, store):
    # R20 (G5 꼬리 원인) 분석용 — 시드별 연도 지표를 그대로 남긴다(결과 표에는 영향 없음)
    rows = []
    for w in ws:
        k = {}
        for key, val in w.k.items():
            try:
                json.dumps(val)
                k[key] = val
            except TypeError:
                pass
        rows.append({"unified": w.unified, "k": k})
    store[name] = rows


def main():
    store = {}
    out = ["# 80시드 비교 (v_world)\n", "## F6. 모델별 80시드 KPI\n",
           "시드 1~80, 값은 모두 채택값. 비율 칸의 ± 는 이항 표준오차(√(p(1−p)/80))\n",
           "| 모델 | 60년 독립 중앙 (25%~75%) | 60년 3~5 시드 | 100년 독립 중앙 | 100년 1~3 시드 | 60년 안 통일 | 50년 안 통일 | 가장 이른 통일 | 출분/년 중앙 | 정체 5년 구간 | 능력 65+ 60년 |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for c in CASES:
        name, wm, v = (c + ({},))[:3]
        ws = VW.run_many(80, wm, v)
        n = len(ws)
        i60 = [w.k["indep"][60] if w.k["factions"][60] else 1 for w in ws]
        i99 = [w.k["indep"][99] if w.k["factions"][99] else 1 for w in ws]
        uy = sorted(w.unified for w in ws if w.unified is not None)
        u60 = sum(1 for y in uy if y < 60)
        se = math.sqrt((u60 / n) * (1 - u60 / n) / n)
        dfr = [sum(w.k["defect"][:100]) / 100 / max(1, statistics.mean(w.k["affiliated"][1:100])) for w in ws]
        st = sum(sum(1 for s in range(0, (w.unified or 100) - 4, 5) if sum(w.k["changes"][s:s + 5]) == 0) for w in ws)
        out.append(f"| {name} | {statistics.median(i60):.0f} ({VW.pct(i60, .25)}~{VW.pct(i60, .75)}) | {sum(1 for x in i60 if 3 <= x <= 5)}/{n} | "
                   f"{statistics.median(i99):.0f} | {sum(1 for x in i99 if 1 <= x <= 3)}/{n} | {u60}/{n} = {u60 / n:.0%} ± {se:.0%} | "
                   f"{sum(1 for y in uy if y < 50)}/{n} | {uy[0] if uy else '—'} | {statistics.median(dfr):.2%} | {st} | "
                   f"{statistics.median(w.k['q65'][60] for w in ws):.0%} |")
        print(out[-1], flush=True)
        dump_k(name, ws, store)
    json.dump(store, open("_seeds80_k.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("out_seeds80.md", "w", encoding="utf-8").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
