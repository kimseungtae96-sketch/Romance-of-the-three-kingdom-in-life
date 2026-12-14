# R11 — G4 후보 값 80시드 확인 (12 문서 6.6 R11 표 출처, v0.2.4)
# 실행: python -X utf8 -I r11_far80.py   (결과: out_r11.md)
# 채택 모델 · 군단 상한 6개당은 seeds80.py 가 남긴 _seeds80_k.json 을 다시 읽고, W_L_INST.FAR 0 만 새로 80시드를 돌린다.
import sys, json, statistics, math
sys.path.insert(0, ".")
import v_world as VW
import econ

ADOPT, CORPS = "**v0.2.3 모델 (D12 + D13)**", "후보 (R11): v0.2.3 모델 · 군단 상한 도시 6개당"


def row(name, recs):
    n = len(recs)
    i60 = [r["k"]["indep"][60] if r["k"]["factions"][60] else 1 for r in recs]
    i99 = [r["k"]["indep"][99] if r["k"]["factions"][99] else 1 for r in recs]
    uy = sorted(r["unified"] for r in recs if r["unified"] is not None)
    u60 = sum(1 for y in uy if y < 60)
    se = math.sqrt((u60 / n) * (1 - u60 / n) / n)
    dfr = [sum(r["k"]["defect"][:100]) / 100 / max(1, statistics.mean(r["k"]["affiliated"][1:100])) for r in recs]
    st = sum(sum(1 for s in range(0, (r["unified"] or 100) - 4, 5) if sum(r["k"]["changes"][s:s + 5]) == 0) for r in recs)
    g99 = statistics.median(r["k"]["gold"][99] for r in recs)
    gmax = statistics.median(max(r["k"]["gold"][:100]) for r in recs)
    ch = statistics.median(sum(r["k"]["changes"][:(r["unified"] or 100)]) / (r["unified"] or 100) for r in recs)
    return (f"| {name} | {statistics.median(i60):.0f} ({VW.pct(i60, .25)}~{VW.pct(i60, .75)}), {sum(1 for x in i60 if 3 <= x <= 5)}/{n} | "
            f"{statistics.median(i99):.0f}, {sum(1 for x in i99 if 1 <= x <= 3)}/{n} | {u60}/{n} = {u60 / n:.0%} ± {se:.0%} | {st} | "
            f"{statistics.median(dfr):.2%} | {ch:.1f} | {g99:,.0f} (시드별 최고 중앙 {gmax:,.0f}) |")


def to_rec(w):
    return {"unified": w.unified, "k": {k: w.k[k] for k in ("indep", "factions", "defect", "affiliated", "changes", "gold")}}


def main():
    d = json.load(open("_seeds80_k.json", encoding="utf-8"))
    ws = VW.run_many(80, {}, {"W_L_INST": {**econ.V["W_L_INST"], "FAR": 0}})
    far = [to_rec(w) for w in ws]
    out = ["# R11 G4 후보 80시드 (v_world)\n", "## R11. G4 후보 값 80시드\n",
           "시드 1~80, v0.2.3 채택 모델. 칸 = 중앙 (25%~75%), 목표 안 시드 수. 비율 ± 는 이항 표준오차. 금 = 도시 평균 금고(G9)\n",
           "| 경우 | 60년 독립 (G3 3~5) | 100년 독립 (G4 1~3) | 60년 안 통일 (G5 ≤ 10%) | 정체 5년 구간 (G7 0) | 출분/년 (G11 1~3%) | 소유 변경/년 (G6 2~6) | 99년 도시 평균 금 (G9) |",
           "|---|---|---|---|---|---|---|---|"]
    out.append(row("채택 모델 그대로", d[ADOPT]))
    out.append(row("`PER_CORPS_MAX` 도시 6개당", d[CORPS]))
    out.append(row("`W_L_INST.FAR` 0", far))
    open("out_r11.md", "w", encoding="utf-8").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
